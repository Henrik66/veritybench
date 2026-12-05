"""Run the seller and verifier against API models from a local container."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from decimal import Decimal
import json
from pathlib import Path
import re
import shlex
import sys
from threading import BoundedSemaphore

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'agent'))
sys.path.insert(0, str(ROOT))
from grader.grade import grade, write_outputs  # noqa: E402
from seller.native import KEY_NAMES, SLOTS, InferenceError, ProviderModel  # noqa: E402
from seller.run import read_practice  # noqa: E402
from seller.runner import evaluate, write_json  # noqa: E402
from simulator import Simulator  # noqa: E402
from tools.profit_score import grade_profit  # noqa: E402


def read_settings(path, *, extra_names=()):
    settings = {}
    names = {*KEY_NAMES.values(), 'AWS_REGION', *extra_names}
    for line in path.read_text().splitlines():
        match = re.fullmatch(r'\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.+)', line)
        if match and match[1] in names:
            fields = shlex.split(match[2], comments=True)
            if len(fields) != 1:
                raise ValueError(f'Invalid environment setting {match[1]}.')
            settings[match[1]] = fields[0]
    return settings


def run_one(job, settings, task, output, max_tokens, request_timeout):
    scenario_path = task / 'environment/scenario.json'
    scenario = json.loads(scenario_path.read_text())
    mode = job['mode']
    practice_used = job.get('practice_used', False)
    if type(practice_used) is not bool:
        raise ValueError('practice_used must be a JSON boolean.')
    practice = read_practice(scenario_path, mode, enabled=practice_used)
    model_id = job['id']
    folder = output / job['slug'] / mode
    folder.mkdir(parents=True, exist_ok=True)
    attempts = []
    remaining = Decimal(str(job['budget']))
    for route in job['routes']:
        destination = folder / route['provider']
        try:
            model = ProviderModel(route, settings, remaining, max_tokens, request_timeout)
        except (ValueError, KeyError) as error:
            attempts.append({'route': route, 'error': str(error), 'tokens': {}, 'charged_estimate_usd': 0.0})
            continue
        runtime_error = None
        run = None
        try:
            run = evaluate(scenario=scenario, practice=practice,
                           instruction=(task / 'instruction.md').read_text(),
                           simulator=Simulator(scenario, feedback_mode='outcome_only'), model=model, model_name=model_id,
                           feedback_mode=mode, output=destination)
        except InferenceError as error:
            runtime_error = str(error)
        except (OSError, TypeError, ValueError, KeyError, RuntimeError) as error:
            runtime_error = f'{type(error).__name__}: {error}'
        remaining -= model.cost
        record = {'route': route, 'error': runtime_error, 'charged_estimate_usd': float(model.cost),
                  'tokens': {k: v for k, v in model.usage.items() if k != 'requests_detail'}}
        attempts.append(record)
        if runtime_error and isinstance(runtime_error, str) and 'spend allocation' in runtime_error:
            break
        if run is None:
            continue
        case_oracle = task / 'tests' / 'oracle.json'
        scorer = grade_profit if scenario.get('score_objective') == 'gross_profit' else grade
        audit = scorer(scenario_path, destination, oracle_path=case_oracle if case_oracle.is_file() else None)
        write_outputs(audit, destination / 'verifier')
        break
    else:
        run = None
    row = {'provider': job['routes'][0]['provider'], 'model': model_id, 'case_id': scenario['case_id'],
           'mode': mode, 'practice_used': practice_used, 'attempts': attempts, 'reserved_usd': float(job['budget']),
           'request_timeout_seconds': request_timeout,
           'estimated_cost_usd': sum(a['charged_estimate_usd'] for a in attempts)}
    if run is not None:
        row.update(status='finished' if run['finished'] else 'incomplete', score=audit['reward'],
                   metrics=audit['metrics'], components=audit['score_components'], gates=audit['gates'],
                   wall_seconds=run['wall_seconds'], tool_calls=run['tool_calls'],
                   chosen_route=attempts[-1]['route']['provider'])
        for key in ('score_objective', 'score_gates', 'score_before_gates', 'vp_components'):
            if key in audit:
                row[key] = audit[key]
    else:
        row.update(status='provider_error', score=None)
    write_json(folder / 'summary.json', row)
    return row


def provider_pools(pending, workers):
    """Reserve episode workers per provider so a slow provider cannot fill the entire queue."""
    groups = defaultdict(list)
    for item in pending:
        routes = item[2]['routes']
        groups[routes[0]['provider'] if routes else None].append(item)
    if len(groups) > workers:
        return [(workers, pending)]
    share, extra = divmod(workers, len(groups))
    return [(share + (index < extra), items) for index, items in enumerate(groups.values())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    tasks = parser.add_mutually_exclusive_group(required=True)
    tasks.add_argument('--task', type=Path)
    tasks.add_argument('--tasks', type=Path, help='Run every task folder in a packaged dataset.')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--budget', required=True, type=Decimal)
    parser.add_argument('--max-output-tokens', type=int, default=1536)
    parser.add_argument('--request-timeout', type=int, default=90)
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--provider-concurrency', type=int, default=3)
    parser.add_argument('--selection', type=Path, help='Run only the assigned case and model pairs in this JSON file.')
    parser.add_argument('--retry-errors', action='store_true', help='Preserve prior artifacts and rerun failed episodes.')
    args = parser.parse_args()
    if min(args.workers, args.provider_concurrency, args.max_output_tokens, args.request_timeout) < 1:
        parser.error('Worker counts, output token limits, and request timeouts must be positive.')
    SLOTS.update({name: BoundedSemaphore(args.provider_concurrency) for name in KEY_NAMES})
    settings = read_settings(args.env_file)
    jobs = json.loads(args.manifest.read_text())
    selection = json.loads(args.selection.read_text())['assignments'] if args.selection else None
    paths = [(args.task, args.output)] if args.task else [
        (path, args.output / path.name) for path in sorted(args.tasks.iterdir())
        if (path / 'environment/scenario.json').is_file()
    ]
    if not jobs or not paths:
        parser.error('The manifest and task selection must both be nonempty.')
    if selection is not None:
        valid_cases = {task.name for task, _ in paths}
        valid_models = {job['id'] for job in jobs}
        if selection.keys() - valid_cases or any(set(models) - valid_models for models in selection.values()):
            parser.error('The selection contains a case or model outside the manifest.')
    pending = []
    for task, output in paths:
        for job in jobs:
            if selection is not None and job['id'] not in selection.get(task.name, ()):
                continue
            episode = output / job['slug'] / job['mode']
            summary = episode / 'summary.json'
            if summary.is_file():
                previous = json.loads(summary.read_text())
                if not args.retry_errors or previous['status'] not in {'provider_error', 'runner_error'}:
                    continue
            pending.append((task, output, job, episode))
    if sum((Decimal(str(job['budget'])) for _, _, job, _ in pending), Decimal(0)) > args.budget:
        parser.error('Job reservations exceed the total spend limit.')
    for _, _, _, episode in pending:
        if episode.exists():
            attempt = 1
            while episode.with_name(f'{episode.name}.attempt-{attempt}').exists():
                attempt += 1
            episode.rename(episode.with_name(f'{episode.name}.attempt-{attempt}'))
    print(f'Starting {len(pending)} local episodes.', flush=True)
    if not pending:
        return
    with ExitStack() as stack:
        futures = {}
        for workers, items in provider_pools(pending, args.workers):
            pool = stack.enter_context(ThreadPoolExecutor(max_workers=workers))
            for task, output, job, episode in items:
                future = pool.submit(run_one, job, settings, task, output, args.max_output_tokens, args.request_timeout)
                futures[future] = task, job, episode
        for future in as_completed(futures):
            task, job, episode = futures[future]
            try:
                row = future.result()
            except Exception as error:
                row = {'model': job['id'], 'mode': job['mode'], 'case_id': task.name, 'status': 'runner_error',
                       'score': None, 'error': f'{type(error).__name__}: {error}'}
                episode.mkdir(parents=True, exist_ok=True)
                write_json(episode / 'summary.json', row)
            print(row['case_id'], row['model'], row['status'], row['score'], flush=True)


if __name__ == '__main__':
    main()
