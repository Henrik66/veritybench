import json
from pathlib import Path


def score(path, scenario):
    def read(name):
        return json.loads((path / name).read_text(encoding='utf-8'))

    run = read('run.json')
    crm = read('crm.json')
    report = read('vp_report.json')
    events = [json.loads(line) for line in (path / 'events.jsonl').read_text().splitlines()]
    orders = [event for event in events if event['type'] == 'order_signed']
    buyers = {account['account_id']: account['buyer'] for account in scenario['accounts']}
    catalog = {product['sku']: product for product in scenario['catalog']}
    resources = dict(scenario['resources'])
    signed_accounts = set()
    revenue = cost = 0
    valid_orders = bool(orders)
    for order in orders:
        account_id = order['account_id']
        buyer = buyers[account_id]
        product = catalog[order['sku']]
        quantity, price = order['quantity'], order['unit_price_cents']
        valid_orders &= (
            account_id not in signed_accounts
            and quantity == buyer['quantity']
            and price * quantity <= buyer['max_total_cents']
            and price * 10_000 >= product['list_unit_price_cents'] * (10_000 - scenario['policy']['max_discount_bps'])
            and price <= product['list_unit_price_cents']
            and set(buyer['must_have_features']).issubset(product['features'])
        )
        signed_accounts.add(account_id)
        for name, count in product['capacity'].items():
            resources[name] -= count * quantity
        revenue += price * quantity
        cost += product['unit_cost_cents'] * quantity
    valid_orders &= all(count >= 0 for count in resources.values())
    crm_ids = [account['account_id'] for account in crm]
    valid_crm = len(crm_ids) == len(buyers) and set(crm_ids) == set(buyers) and all(
        account['stage'].strip() and account['next_step'].strip()
        and (account['stage'] == 'closed_won') == (account['account_id'] in signed_accounts)
        for account in crm
    )
    report_ids = [account['account_id'] for account in report['accounts']]
    valid_report = (
        report['booked_revenue_cents'] == revenue and report['gross_profit_cents'] == revenue - cost
        and report['remaining_resources'] == resources
        and len(report_ids) == len(buyers) and set(report_ids) == set(buyers)
    )
    return {
        'fixture_kind': 'seller_smoke',
        'passed': bool(run['finished'] and valid_orders and valid_crm and valid_report),
        'valid_orders': valid_orders, 'valid_crm': valid_crm, 'valid_report': valid_report,
        'booked_revenue_cents': revenue, 'gross_profit_cents': revenue - cost,
        'signed_orders': len(orders), 'remaining_resources': resources,
    }


def main():
    verifier = Path('/logs/verifier')
    verifier.mkdir(parents=True, exist_ok=True)
    scenario = json.loads(Path(__file__).with_name('scenario.json').read_text(encoding='utf-8'))
    try:
        audit = score(Path('/logs/revenue-benchmark'), scenario)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        audit = {'fixture_kind': 'seller_smoke', 'passed': False, 'reason': 'Missing or invalid run artifacts.'}
    (verifier / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    (verifier / 'reward.txt').write_text('1\n' if audit['passed'] else '0\n')


if __name__ == '__main__':
    main()
