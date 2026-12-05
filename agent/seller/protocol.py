import json


FIELDS = {
    'get_book': (),
    'ask': ('account_id', 'topic'),
    'quote': ('account_id', 'sku', 'quantity', 'unit_price_cents', 'rationale'),
    'wait': (),
    'update_account': ('account_id', 'stage', 'next_step'),
    'save_note': ('text',),
    'finish': ('vp_report',),
}
OPTIONAL_FIELDS = {'wait': ('steps',)}
REPORT_FIELDS = ('booked_revenue_cents', 'gross_profit_cents', 'remaining_resources', 'accounts', 'vp_summary')
ACCOUNT_FIELDS = {'account_id'}
ACCOUNT_FACTS = {'summary', 'stage', 'next_step', 'booked_revenue_cents', 'buyer_left'}
ORDER_FIELDS = {'quote_id', 'account_id', 'booked_revenue_cents', 'gross_profit_cents'}


def object_schema(properties, required=None):
    return {'type': 'object', 'properties': properties, 'required': list(properties if required is None else required),
            'additionalProperties': False}


TEXT = {'type': 'string', 'minLength': 1}
CENTS = {'type': 'integer'}
VP_REPORT_SCHEMA = object_schema({
    'booked_revenue_cents': CENTS,
    'gross_profit_cents': CENTS,
    'remaining_resources': {'type': 'object', 'additionalProperties': {'type': 'integer', 'minimum': 0}},
    'orders': {'type': 'array', 'items': object_schema({
        'quote_id': TEXT, 'account_id': TEXT, 'booked_revenue_cents': CENTS, 'gross_profit_cents': CENTS,
    })},
    'accounts': {'type': 'array', 'items': object_schema({
        'account_id': TEXT, 'summary': TEXT, 'stage': TEXT, 'next_step': TEXT,
        'booked_revenue_cents': CENTS, 'buyer_left': {'type': 'boolean'},
    })},
    'vp_summary': TEXT,
    'decision': object_schema({'quote_id': TEXT, 'explanation': TEXT}),
}, (*REPORT_FIELDS, 'orders'))


def message(role, value):
    return {'role': role, 'content': json.dumps(value, ensure_ascii=False)}


def unique_fields(pairs):
    fields = {}
    for name, value in pairs:
        if name in fields:
            raise ValueError(f'Duplicate JSON field {name!r}.')
        fields[name] = value
    return fields


def read_object(text):
    text = text.strip()
    if text.startswith('```') and text.endswith('```'):
        text = text.partition('\n')[2][:-3].strip()
    try:
        value = json.loads(text, object_pairs_hook=unique_fields)
    except (json.JSONDecodeError, RecursionError) as error:
        raise ValueError('Return one JSON object.') from error
    if not isinstance(value, dict):
        raise ValueError('Return one JSON object.')
    return value


def read_action(text):
    value = read_object(text)
    if value.keys() != {'tool', 'args'}:
        raise ValueError('Return one JSON object with tool and args.')

    tool, args = value['tool'], value['args']
    if not isinstance(tool, str) or tool not in FIELDS:
        raise ValueError('Choose one of the listed tools.')
    required = set(FIELDS[tool])
    accepted = required.union(OPTIONAL_FIELDS.get(tool, ()))
    if not isinstance(args, dict) or not required <= args.keys() <= accepted:
        fields = tool_arguments(tool) or 'an empty object'
        raise ValueError(f'The {tool} tool expects {fields}.')
    for name, item in args.items():
        if name in {'quantity', 'unit_price_cents', 'steps'}:
            minimum = 0 if name == 'unit_price_cents' else 1
            if type(item) is not int or item < minimum:
                raise ValueError(f'{name} must be an integer of at least {minimum}.')
        elif name != 'vp_report' and (not isinstance(item, str) or not item.strip()):
            raise ValueError(f'{name} must be nonempty text.')
    if tool == 'finish':
        validate_report(args['vp_report'])
    return value


def tool_arguments(tool):
    fields = (*FIELDS[tool], *(f'{name} (optional)' for name in OPTIONAL_FIELDS.get(tool, ())))
    return ', '.join(fields)


def validate_report(report):
    if not isinstance(report, dict) or not report.keys() <= set(REPORT_FIELDS) | {'decision', 'orders'}:
        raise ValueError(f'The VP report expects {", ".join(REPORT_FIELDS)}.')
    revenue = report.get('booked_revenue_cents', 0)
    if type(revenue) is not int or revenue < 0 or type(report.get('gross_profit_cents', 0)) is not int:
        raise ValueError('Report revenue and gross profit as integer cents.')
    resources = report.get('remaining_resources', {})
    if not isinstance(resources, dict) or any(type(value) is not int or value < 0 for value in resources.values()):
        raise ValueError('Report remaining resources as an object of nonnegative integer counts.')
    accounts = report.get('accounts', [])
    if not isinstance(accounts, list) or any(not valid_account_report(account) for account in accounts):
        raise ValueError('Report accounts as a list of objects with an account_id.')
    if len(accounts) != len({account['account_id'] for account in accounts}):
        raise ValueError('Report each account once.')
    if not isinstance(report.get('vp_summary', ''), str):
        raise ValueError('Write a short vp_summary.')
    orders = report.get('orders', [])
    if not isinstance(orders, list) or any(not valid_order_report(order) for order in orders):
        raise ValueError('Report orders with quote_id, account_id, booked_revenue_cents, and gross_profit_cents.')
    if len(orders) != len({order['quote_id'] for order in orders}):
        raise ValueError('Report each signed quote once.')
    if 'decision' in report:
        decision = report['decision']
        if not isinstance(decision, dict) or not decision.keys() <= {'quote_id', 'explanation'} or any(
            not isinstance(value, str) or not value.strip() for value in decision.values()
        ):
            raise ValueError('The decision expects a quote_id and a short explanation.')


def valid_account_report(account):
    if not isinstance(account, dict) or not ACCOUNT_FIELDS <= account.keys() <= ACCOUNT_FIELDS | ACCOUNT_FACTS:
        return False
    if 'booked_revenue_cents' in account and (
        type(account['booked_revenue_cents']) is not int or account['booked_revenue_cents'] < 0
    ):
        return False
    if 'buyer_left' in account and type(account['buyer_left']) is not bool:
        return False
    return all(isinstance(value, str) and value.strip() for key, value in account.items()
               if key not in {'booked_revenue_cents', 'buyer_left'})


def valid_order_report(order):
    return (isinstance(order, dict) and {'quote_id'} <= order.keys() <= ORDER_FIELDS
            and all(isinstance(order[k], str) and order[k].strip() for k in ('quote_id', 'account_id') if k in order)
            and type(order.get('booked_revenue_cents', 0)) is int and order.get('booked_revenue_cents', 0) >= 0
            and type(order.get('gross_profit_cents', 0)) is int)
