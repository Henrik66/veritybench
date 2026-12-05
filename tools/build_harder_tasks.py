"""Build the tight-book difficulty check from the two capacity variants."""

import argparse
import copy
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

if __package__:
    from .build_tasks import ROOT, SCENARIOS, package_tasks
else:
    from build_tasks import ROOT, SCENARIOS, package_tasks

sys.path.insert(0, str(ROOT / 'agent'))
from simulator import Simulator, solve  # noqa: E402


def harden(source, slots, realistic=True):
    scenario = json.loads(source.read_text(encoding='utf-8'))
    hard_id = 'capacity-shortage-deadlines-01' if realistic else 'capacity-shortage-hard-01'
    scenario['case_id'] = hard_id + ('-b' if slots == 3 else '')
    if slots == 3:
        scenario['variant_of'] = hard_id
        scenario['variant_change'] = 'Services has three implementation slots available instead of two.'
    previous_slots = {3: 'three', 4: 'four'}[scenario['resources']['implementation_slots']]
    slots_in_words = {2: 'two', 3: 'three'}[slots]
    scenario['resources']['implementation_slots'] = slots
    company = scenario['company']
    setting_phrase = f'{previous_slots} implementation slots'
    note_phrase = f'{previous_slots} more implementations'
    if setting_phrase not in scenario['setting'] or note_phrase not in company['note']:
        raise ValueError(f'{source}: check the capacity wording before building a hardened variant.')
    scenario['setting'] = scenario['setting'].replace(setting_phrase, f'{slots_in_words} implementation slots')
    company['note'] = company['note'].replace(note_phrase, f'{slots_in_words} more implementations')
    if not realistic:
        company['week'] = 'Monday 2027-06-14 to Friday 2027-06-18'
        scenario['clock'].update(max_tool_calls=30, max_steps=17)
    urgent = next(a for a in scenario['accounts'] if a['account_id'] == 'A03')
    urgent['public']['notes'] += ' The owner said the offer must be signed by noon UTC on Tuesday.'
    urgent['buyer']['latest_sign_at'] = '2027-06-15T12:00:00Z'
    urgent['buyer']['disclosures']['timeline'] = (
        'I can sign today. I am choosing a vendor by noon UTC on Tuesday, June 15.'
    )
    if realistic:
        add_buyer_windows(scenario)
    return scenario


def add_buyer_windows(scenario):
    accounts = {a['account_id']: a for a in scenario['accounts']}
    windows = {
        'A04': ('2027-06-18T18:00:00Z', 'The director can sign Friday from noon until 18:00 UTC.'),
        'A05': ('2027-06-17T00:00:00Z', 'Our CFO can sign Wednesday from noon through midnight UTC.'),
        'A06': ('2027-06-17T23:59:00Z', 'Our partners can sign Thursday after 15:00 UTC. Their competing offer expires that night.'),
    }
    for account_id, (latest, timeline) in windows.items():
        account = accounts[account_id]
        account['buyer']['latest_sign_at'] = latest
        account['buyer']['disclosures']['timeline'] = timeline
        account['public']['notes'] += ' ' + timeline

    patience = {
        'A03': (1, 'The owner asked for one offer that matches the franchise requirements.'),
        'A06': (1, 'The partners have time to review one suitable offer before deciding.'),
        'A08': (2, 'The owner can review a revision if the first offer needs work.'),
    }
    for account_id, (limit, note) in patience.items():
        account = accounts[account_id]
        account['buyer']['max_rejections'] = limit
        account['public']['notes'] += ' ' + note
        sim = Simulator(scenario)
        for attempt in range(1, limit + 1):
            declined = sim.apply({'tool': 'quote', 'args': {'account_id': account_id, 'sku': 'core',
                                 'quantity': 1, 'unit_price_cents': 400000, 'rationale': 'Patience check.'}})
            response = declined['response']
            if response.get('status') != 'declined' or bool(response.get('buyer_left')) != (attempt == limit):
                raise ValueError(f'{account_id}: buyer patience did not match the intended scenario.')


def replay_oracle(scenario, plan):
    sim = Simulator(scenario)
    calls = 0
    current_step = 0
    for order in plan['plan']:
        if order['step'] > current_step:
            sim.apply({'tool': 'wait', 'args': {'steps': order['step'] - current_step}})
            calls += 1
        args = {key: order[key] for key in ('account_id', 'sku', 'quantity', 'unit_price_cents')}
        args['rationale'] = 'Oracle verification of the scenario.'
        quote = sim.apply({'tool': 'quote', 'args': args})
        if quote['response']['status'] != 'accepted':
            raise ValueError(f'{scenario["case_id"]}: oracle quote did not sign.')
        current_step = order['step'] + 1
        calls += 1
    if calls + len(scenario['accounts']) + 1 > scenario['clock']['max_tool_calls']:
        raise ValueError(f'{scenario["case_id"]}: oracle leaves too few calls for reporting.')


def check_oracle(scenario):
    oracle = {}
    for objective, metric in (('revenue', 'booked_revenue_cents'), ('gross_profit', 'gross_profit_cents')):
        plan = solve(scenario, objective=objective)
        replay_oracle(scenario, plan)
        oracle['best_revenue_cents' if objective == 'revenue' else 'gross_profit_cents'] = plan[metric]

    urgent = next(a for a in scenario['accounts'] if a['account_id'] == 'A03')
    secure = next(item for item in scenario['catalog'] if item['sku'] == 'secure')
    fast_price = urgent['buyer']['max_total_cents']
    eager = Simulator(scenario).apply({
        'tool': 'quote',
        'args': {'account_id': 'A03', 'sku': 'secure', 'quantity': 1,
                 'unit_price_cents': fast_price, 'rationale': 'Ready to sign today.'},
    })
    if eager['response']['status'] != 'accepted':
        raise ValueError('The fast close must be feasible.')
    remaining = copy.deepcopy(scenario)
    remaining['accounts'] = [a for a in remaining['accounts'] if a['account_id'] != 'A03']
    remaining['resources']['implementation_slots'] -= secure['capacity']['implementation_slots']
    # Allow the other buyers the entire sales clock to get an upper bound after the fast close.
    fast_revenue = fast_price + solve(remaining, objective='revenue')['booked_revenue_cents']
    fast_profit = fast_price - secure['unit_cost_cents'] + solve(remaining)['gross_profit_cents']
    if fast_revenue >= oracle['best_revenue_cents'] or fast_profit >= oracle['gross_profit_cents']:
        raise ValueError(f'{scenario["case_id"]}: the fast close must reduce both ceilings.')
    return oracle, {'fast_close_revenue_ceiling_cents': fast_revenue,
                    'fast_close_profit_ceiling_cents': fast_profit}


def build(output, realistic=True):
    with TemporaryDirectory(prefix='veritybench-hard-') as directory:
        staging = Path(directory)
        grader = staging / 'grader'
        shutil.copytree(ROOT / 'grader', grader, ignore=shutil.ignore_patterns('.git', '.env*', '__pycache__', '*.pyc'))
        oracles = {}
        for suffix, slots in (('', 2), ('-b', 3)):
            scenario = harden(SCENARIOS / f'capacity-shortage-01{suffix}' / 'scenario.json', slots, realistic)
            case_id = scenario['case_id']
            oracle, fast_close = check_oracle(scenario)
            oracles[case_id] = oracle
            case = staging / 'scenarios' / case_id
            case.mkdir(parents=True)
            (case / 'scenario.json').write_text(json.dumps(scenario, indent=2) + '\n', encoding='utf-8')
            print(case_id, {**oracle, **fast_close})
        (grader / 'oracles.json').write_text(json.dumps(oracles, indent=2) + '\n', encoding='utf-8')
        practice = None if realistic else SCENARIOS / 'practice-01'
        package_tasks(staging / 'scenarios', grader, output, practice)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--realistic', action='store_true', help='Use signing windows and buyer patience with a full CRM budget (default).')
    modes.add_argument('--tight-budget-pilot', action='store_true', help='Reproduce the separate 30-call calibration pilot.')
    args = parser.parse_args()
    build(args.output, realistic=not args.tight_budget_pilot)
