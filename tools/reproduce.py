"""Recompute public task references or regrade a supplied episode evidence bundle."""

import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'agent'))
from simulator import solve  # noqa: E402
from tools.profit_score import grade_profit  # noqa: E402
from tools.report_suite import model_stats  # noqa: E402
from tools.run_suite import read_json, redact, save_json  # noqa: E402
from tools.suite_chart import render  # noqa: E402

GRADE_INPUTS = ('run.json', 'events.jsonl', 'crm.json', 'vp_report.json')
GRADER_FILES = {
    'grader/grade.py': 'tests/grade.py',
    'tools/profit_score.py': 'tests/profit_score.py',
    'tools/round_two_score.py': 'tests/round_two_score.py',
}


def protected_artifact(path):
    raw = path.read_text(encoding='utf-8')
    if raw != redact(raw):
        raise ValueError(f'Credential-like content in an evidence input named {path.name}.')
    return raw


def checksums():
    return {name: sha256((ROOT/name).read_bytes()).hexdigest() for name in GRADER_FILES}


def capture(results_path, tasks, archive):
    results_path = results_path.resolve()
    run_root = results_path.parent
    result = read_json(results_path)
    if any(row['status'] in {'queued', 'running', 'pending', 'building', 'in_progress', 'evaluating', 'recovering'}
           for row in result['episodes']):
        raise ValueError('Finish the sweep before capturing a public replay bundle.')
    graders = checksums()
    cases = {}
    for case_id, data in result['cases'].items():
        if not isinstance(case_id, str) or Path(case_id).name != case_id:
            raise ValueError('An unsafe case ID cannot be exported.')
        if any(data['sha256'][packaged] != graders[name] for name, packaged in GRADER_FILES.items()):
            raise ValueError(f'{case_id}: the local grader differs from the one used during the sweep.')
        scenario = protected_artifact(tasks/case_id/'environment/scenario.json')
        if sha256(scenario.encode()).hexdigest() != data['sha256']['environment/scenario.json']:
            raise ValueError(f'{case_id}: local scenario content differs from the sweep.')
        cases[case_id] = {'scenario': scenario, 'oracle': data['oracle'], 'variant_of': data['variant_of'],
                          'scenario_sha256': data['sha256']['environment/scenario.json']}
    episodes = []
    for row in result['episodes']:
        entry = {name: row[name] for name in ('case_id', 'model', 'source', 'status', 'score')}
        if row['score'] is not None:
            folder = (run_root / row['artifacts']).resolve()
            if not folder.is_relative_to(run_root):
                raise ValueError('An evidence path points outside the suite output.')
            inputs = {name: protected_artifact(folder/name) for name in GRADE_INPUTS if (folder/name).is_file()}
            if not set(GRADE_INPUTS[:3]) <= inputs.keys():
                raise ValueError(f'{row["case_id"]}/{row["model"]}: missing grading inputs.')
            entry.update(inputs=inputs, score_components=row['score_components'], score_gates=row['score_gates'])
        episodes.append(entry)
    packed = {'version': 1, 'dataset': result['dataset'], 'dataset_digest': result['dataset_digest'],
              'grader_sha256': graders, 'cases': cases, 'episodes': episodes,
              'models': [{key: model[key] for key in ('model', 'mean_score', 'scored')} for model in result['models']]}
    archive.parent.mkdir(parents=True, exist_ok=True)
    temp = archive.with_suffix('.tmp')
    temp.write_bytes(gzip.compress(json.dumps(packed, separators=(',', ':')).encode(), mtime=0))
    temp.replace(archive)
    print(f'Captured {len(episodes)} episode records in {archive}.')


def reproduce(archive, output):
    with gzip.open(archive, 'rt', encoding='utf-8') as stream:
        packed = json.load(stream)
    if packed['version'] != 1 or packed['grader_sha256'] != checksums():
        raise ValueError('Use the archived grader revision shipped with this evidence bundle.')
    cases = packed['cases']
    expected_models = {model['model']: model for model in packed['models']}
    seen = {(ep['model'], ep['case_id']) for ep in packed['episodes']}
    if len(seen) != len(packed['episodes']) or seen != {(model, case) for model in expected_models for case in cases}:
        raise ValueError('The bundle does not contain a unique row for every model and case.')
    episodes = defaultdict(list)
    with TemporaryDirectory(prefix='veritybench-replay-') as temp:
        stage = Path(temp)
        paths = {}
        for index, (case, data) in enumerate(cases.items()):
            scenario = data['scenario']
            if sha256(scenario.encode()).hexdigest() != data['scenario_sha256']:
                raise ValueError(f'{case}: scenario checksum mismatch.')
            world = json.loads(scenario)
            if (world['case_id'] != case or world.get('variant_of') != data['variant_of']
                    or solve(world)['gross_profit_cents'] != data['oracle']['gross_profit_cents']
                    or solve(world, objective='revenue')['booked_revenue_cents'] != data['oracle']['best_revenue_cents']):
                raise ValueError(f'{case}: the oracle or paired world does not match.')
            world_path = stage/f'case-{index}.json'
            oracle_path = stage/f'oracle-{index}.json'
            world_path.write_text(scenario, encoding='utf-8')
            save_json(oracle_path, data['oracle'])
            paths[case] = world_path, oracle_path
        for entry in packed['episodes']:
            model, case = entry['model'], entry['case_id']
            row = {key: entry[key] for key in ('model', 'case_id', 'source', 'status', 'score')}
            if entry['score'] is not None:
                with TemporaryDirectory(dir=stage) as episode_path:
                    run_folder = Path(episode_path)
                    for name in GRADE_INPUTS:
                        if name in entry['inputs']:
                            (run_folder/name).write_text(entry['inputs'][name], encoding='utf-8')
                    run = read_json(run_folder/'run.json')
                    if (run['case_id'] != case or run['seller_model'] != model or run.get('practice_used') is not False
                            or run.get('score_rubric') != 'profit_with_gates' or run.get('feedback_mode') != 'outcome_only'):
                        raise ValueError(f'{case}/{model}: recorded run settings do not match the release.')
                    world_path, oracle_path = paths[case]
                    audit = grade_profit(world_path, run_folder, oracle_path=oracle_path)
                if (entry['score'] != audit['reward'] or entry['score_gates'] != audit['score_gates']
                        or entry['score_components'] != audit['score_components']):
                    raise ValueError(f'{case}/{model}: replayed grade differs from the published grade.')
                row.update(score=audit['reward'], run=run, metrics=audit['metrics'], score_gates=audit['score_gates'],
                           score_before_gates=audit['score_before_gates'], score_components=audit['score_components'],
                           vp_components=audit['vp_components'])
            episodes[model].append(row)
    models = [model_stats(rows, cases) for rows in episodes.values()]
    for model in models:
        expected = expected_models[model['model']]
        if model['scored'] != expected['scored'] or model['mean_score'] != expected['mean_score']:
            raise ValueError(f'{model["model"]}: the reproduced aggregate differs from the release.')
    complete = sorted((r for r in models if r['complete']), key=lambda r: (-r['mean_score'], r['model']))
    scores = [r['mean_score'] for r in complete]
    result = {'dataset': packed['dataset'], 'dataset_digest': packed['dataset_digest'],
              'cases': {key: {name: value for name, value in case.items() if name != 'scenario'} for key, case in cases.items()},
              'models': models, 'episodes': [episode for runs in episodes.values() for episode in runs],
              'statistics': {'complete_models': len(complete), 'scored_episodes': sum(r['scored'] for r in models),
                             'best_mean_score': max(scores, default=None), 'median_mean_score': median(scores) if scores else None,
                             'spread': round(max(scores)-min(scores), 4) if scores else None}}
    save_json(output/'results.json', result)
    chart = render(result)
    if chart:
        (output/'veritybench-v1.svg').write_text(chart+'\n', encoding='utf-8')
    print(f'{packed["dataset"]}  |  {len(cases)} tasks  |  {result["statistics"]["scored_episodes"]} scores reproduced')
    for row in complete:
        print(f'{row["mean_score"]:.4f}  {row["model"]}')
    print(f'Created {output / "results.json"}.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='Path to an optional episode evidence bundle.')
    parser.add_argument('--output', type=Path, default=ROOT/'build/reproduced-v1')
    parser.add_argument('--capture', type=Path, metavar='RESULTS_JSON')
    parser.add_argument('--tasks', type=Path)
    args = parser.parse_args()
    if args.capture:
        if args.tasks is None or args.archive is None:
            parser.error('Pass --tasks and --archive when capturing evidence.')
        capture(args.capture, args.tasks, args.archive)
    elif args.archive:
        if not args.archive.is_file():
            parser.error(f'Missing replay evidence at {args.archive}.')
        reproduce(args.archive, args.output)
    else:
        from tools.release_tasks import verify_release
        verify_release(args.tasks or ROOT/'tasks')


if __name__ == '__main__':
    main()
