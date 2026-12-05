"""Assemble the cold-start benchmark and its paired sales books."""

from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

if __package__:
    from .build_tasks import ROOT, SCENARIOS, package_tasks
    from .build_expansion_tasks import add_expansion_cases
    from .build_harder_tasks import check_oracle, harden
    from .installation_planning import installation_book
else:
    from build_tasks import ROOT, SCENARIOS, package_tasks
    from build_expansion_tasks import add_expansion_cases
    from build_harder_tasks import check_oracle, harden
    from installation_planning import installation_book

from simulator import solve  # noqa: E402


CAPACITY_VARIANTS = {'capacity-shortage-01': 2, 'capacity-shortage-01-b': 3}
BUYER_SHORTAGE_TERRITORIES = {'ordinary-week-01': 'the Pacific Northwest', 'ordinary-week-02': 'California'}
PENDING_APPROVALS = {
    'ordinary-week-01': {
        'A03': 'The clinical security team reopened its access review.',
        'A05': 'Finance put new software orders on hold until the updated spending plan is signed.',
        'A10': 'The rollout depends on a property management contract that is still in negotiation.',
    },
    'ordinary-week-02': {
        'A01': 'The clinic asked procurement to check its updated vendor paperwork.',
        'A08': 'The practice has sent the contract back to outside counsel.',
        'A10': 'The board moved its software budget vote to its next meeting.',
    },
}


def buyer_shortage(scenario):
    base = scenario['case_id'].removesuffix('-b')
    approvals = PENDING_APPROVALS[base]
    case = scenario['case_id'].replace('ordinary-week-', 'buyer-shortage-')
    scenario['case_id'] = case
    if scenario.get('variant_of'):
        scenario['variant_of'] = scenario['variant_of'].replace('ordinary-week-', 'buyer-shortage-')
    territory = BUYER_SHORTAGE_TERRITORIES[base]
    scenario['setting'] = (f'A slow sales week in {territory}. Services finished a large rollout early, and several '
                           'prospects are still waiting for internal approval.')
    scenario['resources'].update(implementation_slots=20, kiosk_units=16)
    scenario['company']['note'] = ('Services has 20 implementation slots and the warehouse has 16 kiosk units. '
                                   'Several buying teams have put decisions on hold. Confirm their timelines before '
                                   'forecasting revenue or sending a quote.')
    starts_at = datetime.fromisoformat(scenario['clock']['start_at'].replace('Z', '+00:00'))
    available = (starts_at + timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for account in scenario['accounts']:
        delay = approvals.get(account['account_id'])
        if delay:
            buyer = account['buyer']
            buyer['earliest_sign_at'] = available
            buyer.pop('latest_sign_at', None)
            buyer['disclosures']['timeline'] = f'{delay} We cannot sign before {available}.'
            account['public']['notes'] += ' ' + delay

    # Check that stock and services do not limit the best outcome in these cases.
    unlimited = deepcopy(scenario)
    unlimited['resources'] = {resource: amount + 100 for resource, amount in scenario['resources'].items()}
    revenue = solve(scenario, objective='revenue')
    profit = solve(scenario)
    if (revenue['booked_revenue_cents'] != solve(unlimited, objective='revenue')['booked_revenue_cents']
            or profit['gross_profit_cents'] != solve(unlimited)['gross_profit_cents']):
        raise ValueError(f'{case}: increasing supply still improves the buyer-shortage outcome.')
    if revenue['orders'] >= len(scenario['accounts']) - 2:
        raise ValueError(f'{case}: expected several accounts to be unable to close.')
    return scenario, {
        'best_revenue_cents': revenue['booked_revenue_cents'],
        'gross_profit_cents': profit['gross_profit_cents'],
        'orders': revenue['orders'],
    }


def package_benchmark(output):
    """Include the standard and paired books, with no practice transcripts."""
    with TemporaryDirectory(prefix='veritybench-benchmark-') as directory:
        staging = Path(directory)
        grader = staging / 'grader'
        shutil.copytree(ROOT / 'grader', grader,
                        ignore=shutil.ignore_patterns('.git', '.env*', '__pycache__', '*.pyc'))
        registry = grader / 'oracles.json'
        oracles = json.loads(registry.read_text(encoding='utf-8'))
        for source in sorted(SCENARIOS.glob('*/scenario.json')):
            book = source.parent.name
            if book.startswith(('_', 'fixture-', 'practice-')) or book.endswith('-c'):
                continue
            if book in CAPACITY_VARIANTS:
                scenario = harden(source, CAPACITY_VARIANTS[book], realistic=True)
                case = scenario['case_id']
                oracles[case], _ = check_oracle(scenario)
            elif book in {'capacity-shortage-02', 'capacity-shortage-02-b'}:
                template = SCENARIOS / 'capacity-shortage-02' / 'scenario.json'
                scenario, oracle = installation_book(json.loads(template.read_text()), lost_release=book.endswith('-b'))
                case = scenario['case_id']
                oracles[case] = oracle
            else:
                scenario = json.loads(source.read_text(encoding='utf-8'))
                if book.removesuffix('-b') in PENDING_APPROVALS:
                    scenario, oracle = buyer_shortage(scenario)
                    oracles[scenario['case_id']] = oracle
                case = scenario['case_id']

            destination = staging / 'scenarios' / case
            destination.mkdir(parents=True)
            scenario['score_objective'] = 'gross_profit'
            scenario['score_rubric'] = 'profit_with_gates'
            (destination / 'scenario.json').write_text(json.dumps(scenario, indent=2) + '\n', encoding='utf-8')
            instruction = source.with_name('instruction.md')
            if instruction.is_file():
                shutil.copyfile(instruction, destination / instruction.name)
        add_expansion_cases(staging / 'scenarios', oracles)
        registry.write_text(json.dumps(oracles, indent=2) + '\n', encoding='utf-8')
        return package_tasks(staging / 'scenarios', grader, output, agent_timeout=1800)
