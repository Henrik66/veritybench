"""Apply the profit rubric to the existing verifier's audited sales ledger."""

import argparse
import json
import math
from pathlib import Path
import traceback

try:
    from grader.grade import GRADER_VERSION, GradeError, grade, write_outputs
except ModuleNotFoundError as error:
    if error.name != 'grader':
        raise
    from grade import GRADER_VERSION, GradeError, grade, write_outputs


def grade_profit(scenario_path, run_dir, oracle_path=None, *, round_two=None):
    audit = grade(scenario_path, run_dir, oracle_path=oracle_path)
    metrics = audit['metrics']
    best = metrics.get('best_gross_profit_cents')
    earned = metrics['valid_gross_profit_cents']
    if best is None or best < 0:
        raise GradeError('Profit scoring requires a nonnegative gross-profit oracle.')
    if earned > best:
        raise GradeError('Valid gross profit exceeds the supplied profit oracle.')

    # The existing verifier supplies the non-economic components and the integrity gates.
    components = {**audit['score_components']}
    weights = {**audit['score_weights']}
    profit_share = max(0, earned / best) if best else float(earned == 0)
    components.pop('revenue')
    weights['gross_profit'] = weights.pop('revenue')
    components['gross_profit'] = profit_share
    integrity = ('run_finished', 'event_log', 'valid_ledger')
    valid = all(audit['gates'][name]['pass'] for name in integrity)
    score = round(math.fsum(value * weights[name] for name, value in components.items()), 2) if valid else 0.0
    audit.update(
        score_objective='gross_profit',
        score_components={name: round(value, 4) for name, value in components.items()},
        score_weights=weights,
        performance_score=score,
        reward=score,
    )
    if round_two is None:
        round_two = json.loads(scenario_path.read_text()).get('score_rubric') == 'profit_with_gates'
    if round_two:
        if __package__:
            from .round_two_score import apply_round_two
        else:
            from round_two_score import apply_round_two
        return apply_round_two(audit, run_dir, detailed_orders=round_two != 'archive', strict=round_two == 'archive')
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario', type=Path, required=True)
    parser.add_argument('--run-dir', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        audit = grade_profit(args.scenario, args.run_dir)
    except GradeError as exc:
        audit = {'grader_version': GRADER_VERSION, 'reward': 0.0, 'error': str(exc)}
    except Exception:
        audit = {'grader_version': GRADER_VERSION, 'reward': 0.0, 'error': 'grader crashed',
                 'traceback': traceback.format_exc()}
    write_outputs(audit, args.out)
    print(f'Profit score: {audit["reward"]:.2f}')


if __name__ == '__main__':
    main()
