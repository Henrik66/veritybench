"""Package the ten paired extension books as cold-start profit tasks."""

import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

if __package__:
    from . import expansion_equipment, expansion_pipeline, expansion_renewal
    from .build_harder_tasks import replay_oracle
    from .build_tasks import ROOT, SCENARIOS, package_tasks
else:
    import expansion_equipment
    import expansion_pipeline
    import expansion_renewal
    from build_harder_tasks import replay_oracle
    from build_tasks import ROOT, SCENARIOS, package_tasks

from simulator import lint_scenario, solve  # noqa: E402


def add_expansion_cases(source, oracles):
    """Write five validated pairs into a staged corpus and update its oracle registry."""
    scenarios = [
        case for author in (expansion_renewal, expansion_pipeline, expansion_equipment)
        for case in author.build_cases(SCENARIOS)
    ]
    ids = {case['case_id'] for case in scenarios}
    variants = [case['variant_of'] for case in scenarios if case.get('variant_of')]
    bases = {case['case_id'] for case in scenarios if not case.get('variant_of')}
    if len(ids) != 10 or len(scenarios) != 10 or len(variants) != 5 or set(variants) != bases:
        raise ValueError('The extension must contain five distinct base-and-variant pairs.')
    if any((SCENARIOS / case_id).exists() for case_id in ids):
        raise ValueError('Extension IDs must be distinct from the existing scenario IDs.')

    for case in scenarios:
        case_id = case['case_id']
        warnings = lint_scenario(case)
        if warnings:
            raise ValueError(f'{case_id}: ' + ', '.join(warnings))
        case['score_objective'] = 'gross_profit'
        case['score_rubric'] = 'profit_with_gates'
        profit = solve(case)
        revenue = solve(case, objective='revenue')
        replay_oracle(case, profit)
        replay_oracle(case, revenue)
        oracles[case_id] = {'gross_profit_cents': profit['gross_profit_cents'],
                            'best_revenue_cents': revenue['booked_revenue_cents'],
                            'orders': profit['orders']}
        dest = source / case_id
        dest.mkdir(parents=True)
        (dest / 'scenario.json').write_text(json.dumps(case, indent=2) + '\n', encoding='utf-8')


def build(output):
    with TemporaryDirectory(prefix='veritybench-expansion-') as directory:
        staging = Path(directory)
        source = staging / 'scenarios'
        verifier = staging / 'grader'
        shutil.copytree(ROOT / 'grader', verifier,
                        ignore=shutil.ignore_patterns('.git', '.env*', '__pycache__', '*.pyc'))
        oracles = {}
        add_expansion_cases(source, oracles)
        for case_id, oracle in sorted(oracles.items()):
            print(case_id, oracle)
        (verifier / 'oracles.json').write_text(json.dumps(oracles, indent=2) + '\n', encoding='utf-8')
        return package_tasks(source, verifier, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    count = build(args.output)
    print(f'Packaged {count} extension tasks.')
