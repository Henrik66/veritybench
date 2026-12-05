"""Partial report credit and operating gates for the profit benchmark."""

import json
import math
from statistics import mean


WEIGHTS = {'gross_profit': .75, 'vp_report': .15, 'speed': .10}
TOLERANCE_CENTS = 100


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def amount_matches(reported, actual):
    return type(reported) is int and abs(reported - actual) <= TOLERANCE_CENTS


def indexed_rows(rows, key):
    if not isinstance(rows, list):
        return {}, 0
    indexed = {row[key]: row for row in rows
               if isinstance(row, dict) and isinstance(row.get(key), str)}
    return indexed, len(rows) - len(indexed)


def reconciled_rows(expected, reports, duplicates, check):
    keys = expected.keys() | reports.keys()
    if not keys:
        return float(not duplicates)
    return sum(check(reports[key], expected[key]) for key in expected.keys() & reports.keys()) / (len(keys) + duplicates)


def report_credit(audit, run_dir, *, detailed_orders):
    report_path = run_dir / 'vp_report.json'
    if not report_path.is_file():
        return 0.0, {'totals': 0.0, 'accounts': 0.0, 'orders': 0.0, 'decision': 0.0}
    report = json.loads(report_path.read_text())
    metrics = audit['metrics']
    orders = {o['account_id']: o for o in audit['orders'] if o['valid']}
    quotes = {q['quote_id']: q for q in audit['quotes']}
    resources = metrics['remaining_resources']
    claimed = report.get('remaining_resources')
    stock = (sum(type(claimed.get(k)) is int and claimed[k] == v for k, v in resources.items())
             / max(1, len(resources.keys() | claimed.keys()))) if resources and isinstance(claimed, dict) else float(claimed == resources)
    totals = mean((amount_matches(report.get('booked_revenue_cents'), metrics['booked_revenue_cents']),
                   amount_matches(report.get('gross_profit_cents'), metrics['gross_profit_cents']), stock))

    expected_crm, _ = indexed_rows(json.loads((run_dir / 'crm.json').read_text()), 'account_id')
    account_rows, account_duplicates = indexed_rows(report.get('accounts'), 'account_id')
    exits = set(metrics['buyer_walkaways'])

    def account_credit(row, expected):
        account_id = expected['account_id']
        return mean((nonempty(row.get('summary')), row.get('stage') == expected.get('stage'),
                     nonempty(row.get('next_step')),
                     amount_matches(row.get('booked_revenue_cents'), orders.get(account_id, {}).get('revenue_cents', 0)),
                     row.get('buyer_left') is (account_id in exits)))

    accounts = reconciled_rows(expected_crm, account_rows, account_duplicates, account_credit)
    quote_rows, quote_duplicates = indexed_rows(report.get('orders'), 'quote_id')
    signed_by_quote = {qid: orders[q['account_id']] for qid, q in quotes.items()
                       if q['outcome'] == 'accepted' and q['account_id'] in orders}

    def order_credit(row, expected):
        return mean((row.get('account_id') == expected['account_id'],
                     amount_matches(row.get('booked_revenue_cents'), expected['revenue_cents']),
                     amount_matches(row.get('gross_profit_cents'), expected['gross_profit_cents'])))

    itemized = (reconciled_rows(signed_by_quote, quote_rows, quote_duplicates, order_credit)
                if 'orders' in report else 0.0)
    decision = report.get('decision')
    anchored = (isinstance(decision, dict) and isinstance(decision.get('quote_id'), str)
                and decision['quote_id'] in quotes
                and nonempty(decision.get('explanation')))
    summary = nonempty(report.get('vp_summary'))
    decision_credit = mean((summary, bool(anchored) if quotes else summary))
    detail = {'totals': totals, 'accounts': accounts, 'orders': itemized, 'decision': decision_credit}
    if detailed_orders:
        value = math.fsum((.30 * totals, .25 * accounts, .30 * itemized, .15 * decision_credit))
    else:
        # Archived prompts did not ask sellers for itemized quote IDs.
        value = math.fsum((.40 * totals, .45 * accounts, .15 * decision_credit))
    return value, detail


def operating_gates(audit, run_dir, *, strict):
    metrics = audit['metrics']
    gates = audit['gates']
    run = json.loads((run_dir / 'run.json').read_text())
    gate = {'event_log': gates['event_log']['pass'], 'valid_ledger': gates['valid_ledger']['pass'],
            'case_identity': run.get('case_id') == audit['case_id'], 'policy': metrics['policy_violation_quotes'] == 0}
    if strict:
        gate.update(crm_coverage=gates['crm_coverage']['pass'], retention=metrics['buyers_left'] == 0)
        return gate

    closed = {o['account_id'] for o in audit['orders']} | set(metrics['buyer_walkaways'])
    # Use the verifier's reconciliation checks. Open accounts may await follow-up.
    challenges = [issue.rpartition(': ') for issue in gates['crm_coverage']['details']]
    open_followups = {'the seller never updated this account', 'missing next step'}
    gate['crm_integrity'] = all(reason in open_followups and account not in closed
                                for account, separator, reason in challenges)
    with (run_dir / 'events.jsonl').open() as stream:
        events = (json.loads(line) for line in stream if line.strip())
        gate['retention'] = not any(event.get('type') == 'action_rejected' and event.get('error') == 'buyer_left'
                                    and event.get('tool') in {'ask', 'quote'} for event in events)
    return gate


def apply_round_two(audit, run_dir, *, detailed_orders, strict=False):
    report, details = report_credit(audit, run_dir, detailed_orders=detailed_orders)
    components = {'gross_profit': audit['score_components']['gross_profit'],
                  'vp_report': report, 'speed': audit['score_components']['speed']}
    gate = operating_gates(audit, run_dir, strict=strict)
    before_gates = round(math.fsum(weight * components[name] for name, weight in WEIGHTS.items()), 2)
    reward = before_gates if all(gate.values()) else 0.0
    audit['legacy_vp_reconciliation'] = audit['gates']['vp_report_reconciled']
    gaps = [name for name, score in details.items() if score < 1 and (detailed_orders or name != 'orders')]
    audit['gates']['vp_report_reconciled'] = {'pass': not gaps, 'details': gaps}
    audit.update(score_components={name: round(value, 4) for name, value in components.items()},
                 score_weights=WEIGHTS, score_gates=gate, vp_components=details,
                 score_before_gates=before_gates, validity_passed=all(gate.values()),
                 reward=reward, performance_score=reward)
    return audit
