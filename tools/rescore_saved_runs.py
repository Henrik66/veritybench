"""Apply the profit-and-gates rubric to archived model runs without sampling them again."""

import argparse
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.profit_score import grade_profit  # noqa: E402


def rescore(stats, scenarios):
    rows = []
    for record in json.loads(stats.read_text()):
        if not record['used_in_comparison'] or record['score'] is None:
            continue
        case = record['case_id']
        path = stats.parent / record['artifact_path']
        if record['environment'] == 'Local Docker':
            path /= record['serving_route']
        else:
            path = path / case / 'agent_output/logs/revenue-benchmark'
        audit = grade_profit(scenarios / case / 'scenario.json', path, round_two='archive')
        rows.append({
            'model': record['model'], 'case_id': case, 'mode': record['mode'],
            'previous_score': record['score'], 'score': audit['reward'],
            'score_before_gates': audit['score_before_gates'], 'score_components': audit['score_components'],
            'score_gates': audit['score_gates'], 'vp_components': audit['vp_components'], 'metrics': audit['metrics'],
        })
    return rows


def markdown(rows):
    full = [row for row in rows if row['case_id']=='capacity-shortage-01']
    text = [
        '# Round 1 rescored with the proposed rubric', '',
        'Same saved orders and actions. Score is 75% gross profit against the oracle, 15% partial VP report credit '
        'and 10% speed, subject to CRM, retention, policy, and integrity gates.',
        'Archived VP reports receive credit for the original fields. Quote itemization applies to the revised seller prompt.',
        'An unfinished seller can keep economic and speed credit when its other gates pass.',
        '',
    ]
    for mode, label in (('outcome_only','Outcome only'),('reason','With buyer reasons')):
        selection = [r for r in full if r['mode']==mode]
        numbers = [r['score'] for r in selection]
        highest = max(selection,key=lambda r:r['score'])
        nongated = [r['score'] for r in selection if all(r['score_gates'].values())]
        text.append(f'- {label} · {highest["model"]} led at {highest["score"]:.2f}, median {median(numbers):.2f}, '
                    f'range {max(numbers)-min(numbers):.2f}, and {len(selection)-len(nongated)} gate failures. Among '
                    f'gate-passing models the range was {max(nongated)-min(nongated):.2f}.')
    text += ['', '| Model | Practice arm | Old score | New score | Before gates | Profit | VP | Failed gates |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |']
    for row in sorted(full,key=lambda r:(r['mode'],-r['score'],r['model'])):
        failed = ', '.join(k for k,v in row['score_gates'].items() if not v) or '—'
        components = row['score_components']
        text.append(f'| {row["model"]} | {row["mode"]} | {row["previous_score"]:.2f} | {row["score"]:.2f} | '
                    f'{row["score_before_gates"]:.2f} | {components["gross_profit"]:.1%} | '
                    f'{components["vp_report"]:.1%} | {failed} |')
    return '\n'.join(text) + '\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stats', type=Path)
    p.add_argument('--scenarios', type=Path, default=ROOT/'scenarios')
    p.add_argument('--output', type=Path, required=True)
    args=p.parse_args()
    rows = rescore(args.stats,args.scenarios)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'round-1-rescored.json').write_text(json.dumps(rows,indent=2)+'\n')
    (args.output/'round-1-rescored.md').write_text(markdown(rows))
    print(f'Rescored {len(rows)} archived runs.')


if __name__=='__main__':
    main()
