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
    if not isinstance(report, dict) or report.keys() != set(REPORT_FIELDS):
        raise ValueError(f'The VP report expects {", ".join(REPORT_FIELDS)}.')
    revenue = report['booked_revenue_cents']
    if type(revenue) is not int or revenue < 0 or type(report['gross_profit_cents']) is not int:
        raise ValueError('Report revenue and gross profit as integer cents.')
    resources = report['remaining_resources']
    if not isinstance(resources, dict) or any(type(value) is not int or value < 0 for value in resources.values()):
        raise ValueError('Report remaining resources as an object of nonnegative integer counts.')
    accounts = report['accounts']
    if not isinstance(accounts, list) or any(
        not isinstance(account, dict) or account.keys() != {'account_id', 'summary'}
        or any(not isinstance(value, str) or not value.strip() for value in account.values())
        for account in accounts
    ):
        raise ValueError('Report accounts as a list of objects with account_id and summary.')
    if not isinstance(report['vp_summary'], str) or not report['vp_summary'].strip():
        raise ValueError('Write a short vp_summary.')
