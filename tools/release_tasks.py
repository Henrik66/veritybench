"""Materialize or verify reviewable, executable VerityBench task folders."""

import argparse
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'agent'))
sys.path.insert(0, str(ROOT))
from simulator import Simulator, lint_scenario, solve  # noqa: E402
from seller.runner import evaluate  # noqa: E402
from tools.build_benchmark_tasks import package_benchmark  # noqa: E402
from tools.profit_score import grade_profit  # noqa: E402
from tools.run_suite import read_json, save_json  # noqa: E402


def reference_trace(scenario, oracle):
    sim = Simulator(scenario, feedback_mode='outcome_only')
    actions = []
    orders = []

    def apply(tool, args):
        action = {'tool': tool, 'args': args}
        actions.append(action)
        return sim.apply(action)['response']

    for order in oracle['plan']:
        if order['step'] > sim.step:
            apply('wait', {'steps': order['step'] - sim.step})
        quote = {key: order[key] for key in ('account_id', 'sku', 'quantity', 'unit_price_cents')}
        response = apply('quote', {**quote, 'rationale': 'Reference plan using the task’s full-information oracle.'})
        if response['status'] != 'accepted':
            raise ValueError(f'{scenario["case_id"]}: reference order did not sign.')
        unit_cost = next(sku['unit_cost_cents'] for sku in scenario['catalog'] if sku['sku'] == quote['sku'])
        booked = response['order_total_cents']
        orders.append({'quote_id': response['quote_id'], 'account_id': quote['account_id'],
                       'booked_revenue_cents': booked, 'gross_profit_cents': booked - unit_cost * quote['quantity']})
    by_account = {order['account_id']: order for order in orders}
    report_accounts = []
    for account in sim.snapshot()['accounts']:
        account_id = account['account_id']
        order = by_account.get(account_id)
        buyer_left = bool(account.get('buyer_left'))
        stage, next_step = ('closed_won', 'Schedule fulfillment for the signed order.') if order else (
            ('closed_lost', 'Record the buyer exit.') if buyer_left else ('on_hold', 'Review the opportunity next week.'))
        apply('update_account', {'account_id': account_id, 'stage': stage, 'next_step': next_step})
        report_accounts.append({'account_id': account_id, 'stage': stage, 'next_step': next_step,
                                'summary': 'Signed order.' if order else 'No order signed this week.',
                                'booked_revenue_cents': order['booked_revenue_cents'] if order else 0,
                                'buyer_left': buyer_left})
    actual = sim.summary()
    report = {'booked_revenue_cents': actual['booked_revenue_cents'], 'gross_profit_cents': actual['gross_profit_cents'],
              'remaining_resources': actual['remaining_resources'], 'accounts': report_accounts, 'orders': orders,
              'vp_summary': 'The reference selected the feasible orders with the highest combined gross profit.'}
    if orders:
        report['decision'] = {'quote_id': orders[0]['quote_id'], 'explanation': 'This order was part of the feasible plan.'}
    apply('finish', {'vp_report': report})
    return actions


def verify_task(task, stage):
    files = task / 'environment/scenario.json', task / 'tests/scenario.json'
    if files[0].read_bytes() != files[1].read_bytes():
        raise ValueError(f'{task.name}: environment and grader scenarios differ.')
    scenario = read_json(files[0])
    if (scenario['case_id'] != task.name or scenario['score_rubric'] != 'profit_with_gates'
            or any((task/'environment').glob('practice_*.md')) or lint_scenario(scenario)):
        raise ValueError(f'{task.name}: invalid cold-start task.')
    grader_files = {'grade.py': 'grader/grade.py', 'profit_score.py': 'tools/profit_score.py',
                    'round_two_score.py': 'tools/round_two_score.py', 'test.sh': 'tools/profit_verifier.sh'}
    if any((task/'tests'/name).read_bytes() != (ROOT/source).read_bytes() for name, source in grader_files.items()):
        raise ValueError(f'{task.name}: released verifier differs from the checked-in verifier.')
    oracle_path = task / 'tests/oracle.json'
    oracle = read_json(oracle_path)
    if read_json(task/'tests/oracles.json').get(task.name) != oracle:
        raise ValueError(f'{task.name}: standalone verifier oracle differs from the packaged oracle.')
    planned = solve(scenario)
    if (oracle['gross_profit_cents'] != planned['gross_profit_cents']
            or oracle['best_revenue_cents'] != solve(scenario, objective='revenue')['booked_revenue_cents']):
        raise ValueError(f'{task.name}: oracle values differ from the computed maxima.')
    actions = iter(read_json(task/'solution/reference_trace.json'))
    run = evaluate(scenario=scenario, practice='', instruction=(task/'instruction.md').read_text(),
                   simulator=Simulator(scenario, feedback_mode='outcome_only'),
                   model=lambda _: json.dumps(next(actions)), model_name='oracle_reference',
                   feedback_mode='outcome_only', output=stage/task.name)
    audit = grade_profit(files[1], stage/task.name, oracle_path=oracle_path)
    if (not run['finished'] or next(actions, None) is not None or not all(audit['score_gates'].values())
            or audit['metrics']['valid_gross_profit_cents'] != oracle['gross_profit_cents']
            or audit['score_components']['vp_report'] != 1):
        raise ValueError(f'{task.name}: reference failed the verified profit or report criteria.')
    return {'case_id': task.name, 'profit_cents': audit['metrics']['valid_gross_profit_cents'],
            'reference_score': audit['reward'], 'tool_calls': run['tool_calls'], 'variant_of': scenario.get('variant_of')}


def materialize(tasks, source):
    if tasks.exists() and (not tasks.is_dir() or any(tasks.iterdir())):
        raise ValueError('Choose an empty directory to materialize the published tasks.')
    tasks.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.veritybench-release-', dir=tasks.parent) as temp:
        stage = Path(temp)
        if source is None:
            source = stage/'packaged'
            package_benchmark(source)
        contents = stage/'tasks'
        contents.mkdir()
        for case in sorted(source.iterdir()):
            if not (case/'environment/scenario.json').is_file():
                continue
            task = contents/case.name
            omitted = shutil.ignore_patterns('test_grade.py', 'test_judge.py', 'judge.py', 'README.md', '__pycache__')
            shutil.copytree(case, task, ignore=omitted)
            scenario = read_json(task/'environment/scenario.json')
            solution = task/'solution/reference_trace.json'
            save_json(solution, reference_trace(scenario, solve(scenario)))
            variant = f' Paired variant of `{scenario["variant_of"]}`. {scenario.get("variant_change", "")}' if scenario.get('variant_of') else ''
            (task/'README.md').write_text(f'# {case.name}\n\n{scenario["setting"]}{variant}\n\n'
                                          f'{len(scenario["accounts"])} accounts. The reference trace in `solution/` '
                                          'uses the full-information profit oracle. The seller receives the CRM and catalog.\n',
                                          encoding='utf-8')
        contents.replace(tasks)


def verify_release(tasks):
    with TemporaryDirectory(prefix='veritybench-task-reference-') as temp:
        rows = [verify_task(task, Path(temp)) for task in sorted(tasks.iterdir()) if (task/'task.toml').is_file()]
    if len(rows) != 36 or len({row['variant_of'] for row in rows if row['variant_of']}) != 18:
        raise ValueError('The public release must contain 36 cases in 18 pairs.')
    for row in rows:
        print(f'{row["case_id"]:32}  ${row["profit_cents"]/100:>10,.2f}  {row["reference_score"]:.2f}  '
              f'{row["tool_calls"]:>2} calls')
    print('Verified all 36 reference plans and both oracles for every task.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tasks', default=ROOT/'tasks', type=Path)
    parser.add_argument('--source', type=Path, help='Use an already packaged bundle when materializing the release.')
    parser.add_argument('--materialize', action='store_true')
    args = parser.parse_args()
    if args.materialize:
        materialize(args.tasks, args.source)
    verify_release(args.tasks)


if __name__ == '__main__':
    main()
