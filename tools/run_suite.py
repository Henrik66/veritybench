"""Run the pinned full VerityBench dataset locally and on Valkyrie."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import urlsplit

if __package__:
    from .build_tasks import BASE_IMAGE, ROOT
else:
    from build_tasks import BASE_IMAGE, ROOT


DEFAULT_CONFIG = ROOT / 'tools/suite-models.json'
TERMINAL = {'FINISHED', 'COMPLETED', 'ERROR', 'STOPPED', 'CANCELLED', 'CANCELED'}
AGENT_ARTIFACTS = ('run.json', 'events.jsonl', 'trace.jsonl', 'crm.json', 'vp_report.json', 'notes.md', 'model_usage.json')
VERIFIER_ARTIFACTS = ('audit.json', 'run.json', 'reward.txt', 'details.json')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def local_episode_folder(root, case, job, shard, speed_up=None):
    if job['id'] in (speed_up or {}).get('assignments', {}).get(case, ()):
        directory = 'speed-up/local'
    elif case in shard.get('cases', ()) and job['id'] in shard.get('models', ()):
        directory = 'google-fast/local'
    else:
        directory = 'local'
    return root/directory/case/job['slug']/job['mode']


def hosted_recoveries(root, job):
    folder = root/'transport-recovery'/job['slug']
    files = [folder/'recovery.json', *sorted((folder/'batches').glob('*/recovery.json'))]
    recovered = {}
    for path in files:
        if not path.is_file():
            continue
        record = read_json(path)
        cases = record.pop('cases', {})
        for case in record.get('case_ids', [record.get('case_id')]):
            previous = recovered.get(case)
            if previous and previous[1]['status'] == 'finished':
                continue
            recovered[case] = path.parent/case, {**record, 'case_id': case, **cases.get(case, {})}
    return recovered


def redact(text):
    text = re.sub(r'(?i)(bearer\s+|(?:token|key|secret)=)\S+', r'\1[redacted]', text or '')
    return re.sub(r'\b(?:sk-|cog_|AIza|AKIA|ASIA)[\w-]{12,}', '[redacted]', text)


def cli_json(command, timeout=60):
    result = subprocess.run(command, text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        detail = (result.stderr or result.stdout).splitlines()
        # Show the command category without logging its arguments or response secrets.
        safe = next((line for line in detail if line.lower().startswith('error:')), '')
        raise RuntimeError(redact(safe)[:220] or f'{Path(command[0]).name} exited {result.returncode}.')
    return json.loads(result.stdout)


def inventory(folder):
    rows = {}
    for task in sorted(folder.iterdir()):
        world = task / 'environment/scenario.json'
        if not world.is_file():
            continue
        case = read_json(world)
        if (case['case_id'] != task.name or case.get('score_rubric') != 'profit_with_gates'
                or list((task / 'environment').glob('practice_*.md'))):
            raise ValueError(f'{task.name}: expected an unchanged cold-start profit task.')
        files = ('environment/scenario.json', 'instruction.md', 'task.toml', 'tests/oracle.json',
                 'tests/grade.py', 'tests/profit_score.py', 'tests/round_two_score.py')
        checksums = {name: sha256((task / name).read_bytes()).hexdigest() for name in files}
        rows[task.name] = {'case_id': task.name, 'variant_of': case.get('variant_of'), 'setting': case['setting'],
                           'accounts': len(case['accounts']), 'clock': case['clock'],
                           'oracle': read_json(task / 'tests/oracle.json'), 'sha256': checksums}
    if not rows:
        raise ValueError('Build the benchmark task folders first.')
    return rows


def check_remote(valk, config, cases):
    rows = cli_json(valk + ['dataset', 'task', 'list', config['dataset'], '--json'])
    if not isinstance(rows, list) or len(rows) != len(cases) or {row['task_id'] for row in rows} != cases.keys():
        raise ValueError('The immutable hosted revision has different task IDs from the local bundle.')
    return {row['task_id']: row['digest'] for row in rows}


def run_local(args, config, cases):
    img = args.docker_image
    jobs = config['local']
    save_json(args.output / 'local-jobs.json', jobs)
    budget = sum(job['budget'] for job in jobs) * len(cases)
    source = args.output / 'source'
    if not source.is_dir():
        with TemporaryDirectory(prefix='.source-', dir=args.output) as directory:
            stage = Path(directory) / 'source'
            stage.mkdir()
            for folder in ('agent', 'grader', 'tools'):
                shutil.copytree(ROOT / folder, stage / folder, ignore=shutil.ignore_patterns('.git', '__pycache__', '.env*'))
            stage.rename(source)
    command = [
        'docker', 'run', '--rm', '-v', f'{source}:/repo:ro', '-v', f'{args.tasks}:/tasks:ro',
        '-v', f'{args.env_file}:/credentials.env:ro', '-v', f'{args.output}:/output', img,
        'python3', '/repo/tools/run_local_models.py', '--env-file', '/credentials.env',
        '--manifest', '/output/local-jobs.json', '--tasks', '/tasks', '--output', '/output/local',
        '--budget', str(budget), '--max-output-tokens', str(config['completion_tokens']),
        '--workers', str(args.local_workers), '--provider-concurrency', str(args.provider_concurrency),
    ]
    if args.retry_local_errors:
        command.append('--retry-errors')
    return subprocess.run(command).returncode


def modal_inference(valk, args, config, job):
    info = cli_json(['uvx', '--cache-dir', args.uv_cache, '--from', 'modal', 'modal', 'endpoint', 'info',
                     '-e', args.modal_environment, '--json', job['endpoint']])
    url = urlsplit(info.get('service_url') or '')
    if not (info.get('repo_id') == job['id'] and info.get('serving_mode') == 'shared'
            and url.scheme == 'https' and url.hostname and url.hostname.endswith(('.modal.direct', '.modal.run'))
            and not url.username and not url.password and not url.query and not url.fragment):
        raise ValueError(f'The expected shared Modal endpoint is unavailable for {job["id"]}.')
    settings = {'base_url': url.geturl().rstrip('/') + '/v1', 'completion_tokens': config['completion_tokens'],
                'feedback_mode': 'outcome_only', 'practice_used': 'false',
                'request_bytes': 1048576, 'max_requests': 75, 'request_timeout': 150,
                'token_budget_cents': 3000, 'input_price': job['input_price'], 'output_price': job['output_price']}
    return settings, ('OPENAI_API_KEY', args.modal_secret)


def begin(valk, args, config, job, case_count):
    label = f'{args.label}-{job["slug"]}'
    found = cli_json(valk + ['run', 'list', '--label', label, '--limit', '2', '--json'])
    if isinstance(found, dict):
        found = found.get('benchmarks')
    if not isinstance(found, list):
        raise ValueError('Valkyrie returned an unexpected run-list response.')
    if found:
        if len(found) != 1:
            raise ValueError(f'More than one run uses the label {label}.')
        record = found[0]
        run_id = record.get('id') or record.get('run_id') or record.get('benchmark_id')
        if not isinstance(run_id, str) or not re.fullmatch(r'[0-9a-f-]{36}', run_id):
            raise ValueError(f'Could not recover the run ID for {label}.')
        check = cli_json(valk + ['run', 'show', run_id, '--json'])
        run = check['run']
        if (record.get('dataset_version') not in {config['dataset'], config['dataset_digest']}
                or run.get('executor_artifact_digest') != config['agent_sha256']
                or run['details']['total_tasks'] != case_count):
            raise ValueError(f'The existing run with label {label} is for a different suite.')
        return {'model': job['id'], 'label': label, 'run_id': run_id}

    native = job.get('native_api')
    if native:
        settings, secret = native['kwargs'], native['secret_mapping']
        concurrency = native['concurrency']
    else:
        settings, secret = modal_inference(valk, args, config, job)
        concurrency = args.modal_concurrency
    command = valk + [
        'run', 'start', '--agent', config['agent'], '--dataset', config['dataset'], '--provider', 'modal',
        '--model', job['id'], '--concurrency', str(concurrency), '--label', label,
        '-s', *secret, '--json',
    ]
    for key, value in settings.items():
        command.extend(('-k', key, str(value)))
    result = cli_json(command)
    return {'model': job['id'], 'label': label, 'run_id': result['run_ids'][0]}


def copy_episode_artifacts(temp, dest, cases):
    for case in cases:
        bundle = temp / case
        for paths, names in ((Path('agent_output/logs/revenue-benchmark'), AGENT_ARTIFACTS),
                             (Path('verifier_output/verifier'), VERIFIER_ARTIFACTS)):
            for name in names:
                source = bundle / paths / name
                if source.is_file():
                    target = dest / case / paths / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, target)


def fetch_hosted(valk, args, config, cases, job, entry):
    folder = args.output / 'modal' / job['slug']
    finished = folder / 'collected.json'
    if finished.is_file():
        return True
    run_id = entry['run_id']
    state = cli_json(valk + ['run', 'show', run_id, '--json'])['run']
    digest = state.get('executor_artifact_digest')
    if digest and digest != config['agent_sha256']:
        cli_json(valk + ['run', 'stop', run_id, '--yes', '--json'])
        raise ValueError(f'{job["id"]}: hosted agent checksum does not match the suite.')
    details = state['details']
    status = details['status']
    counts = {'status': status, 'total_tasks': details['total_tasks'], 'finished_tasks': details['finished_tasks'],
              'task_breakdown': details.get('task_breakdown')}
    save_json(folder / 'progress.json', counts)
    if status not in TERMINAL:
        return False
    if not digest:
        raise ValueError(f'{job["id"]}: hosted run has no agent checksum to verify.')
    tasks = cli_json(valk + ['run', 'tasks', run_id, '--limit', str(len(cases)), '--json'])
    if not isinstance(tasks, list):
        tasks = tasks['tasks']
    safe = [{**{key: task.get(key) for key in ('task_id', 'status', 'failure_category', 'started_at', 'finished_at')},
             'error_message': redact(task.get('error_message'))} for task in tasks]
    with TemporaryDirectory(prefix='.download-', dir=folder) as temporary:
        directory = Path(temporary)
        result = subprocess.run(valk + ['run', 'download', run_id, '--output', str(directory)],
                                text=True, capture_output=True, timeout=360)
        if result.returncode and details['finished_tasks']:
            raise RuntimeError(f'Could not retrieve completed artifacts for {job["id"]}.')
        copy_episode_artifacts(directory, folder, cases)
    save_json(finished, {**entry, **counts, 'official_score': state.get('final_score'), 'tasks': safe})
    print(f'{job["id"]}: {status}, {details["finished_tasks"]}/{len(cases)} finished', flush=True)
    return True


def retry_hosted(valk, args, job, entry):
    """Retry only unscored cases with an observed transient provider failure."""
    folder = args.output / 'modal' / job['slug']
    collected = folder / 'collected.json'
    history = folder / 'retry-1'
    if not collected.is_file() or history.exists():
        return
    run_id = entry['run_id']
    retry = []
    for task in read_json(collected)['tasks']:
        if task['status'].upper() != 'ERROR':
            continue
        case = task['task_id']
        logs = subprocess.run(valk + ['run', 'logs', run_id, '--task-id', case],
                              text=True, capture_output=True, timeout=25)
        if not logs.returncode and re.search(r'Model API could not be reached or timed out|'
                                              r'(?:Model API returned|openai|anthropic|google|bedrock) HTTP (?:429|50[0-4]|529)\b|'
                                              r'(?:openai|anthropic|google|bedrock) connection or response error', logs.stdout):
            retry.append(case)
    if not retry:
        return
    history.mkdir()
    shutil.copyfile(collected, history / 'collected.json')
    save_json(history / 'requested.json', {'run_id': run_id, 'case_ids': retry})
    for case in retry:
        previous = folder / case
        if previous.is_dir():
            shutil.copytree(previous, history / case)
    result = subprocess.run(valk + ['run', 'retry', run_id, '--task-ids', ','.join(retry),
                                    '--concurrency', str(args.modal_concurrency)],
                            text=True, capture_output=True, timeout=75)
    if result.returncode:
        raise RuntimeError(f'Valkyrie did not confirm the retry for {job["id"]}.')
    collected.unlink()
    print(f'{job["id"]}: retrying {len(retry)} provider-failed tasks', flush=True)


def hosted(args, config, cases, valk):
    manifest = args.output / 'hosted-runs.json'
    rows = read_json(manifest) if manifest.is_file() else {}
    jobs = config['modal']
    with ThreadPoolExecutor(max_workers=4) as pool:
        starts = {pool.submit(begin, valk, args, config, job, len(cases)): job for job in jobs if not rows.get(job['id'], {}).get('run_id')}
        for future in as_completed(starts):
            job = starts[future]
            try:
                entry = future.result()
            except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as exc:
                entry = {'model': job['id'], 'start_error': str(exc)}
            rows[job['id']] = entry
            save_json(manifest, rows)
            print(f'{job["id"]}: {entry.get("run_id") or entry["start_error"]}', flush=True)
        waiting = [job for job in jobs if rows[job['id']].get('run_id')]
        if args.retry_modal_errors:
            retries = {pool.submit(retry_hosted, valk, args, job, rows[job['id']]): job for job in waiting}
            for future in as_completed(retries):
                try:
                    future.result()
                except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as exc:
                    print(redact(str(exc)), flush=True)
        failures = {}
        while waiting:
            checks = {pool.submit(fetch_hosted, valk, args, config, cases, job, rows[job['id']]): job for job in waiting}
            waiting = []
            for future in as_completed(checks):
                job = checks[future]
                name = job['id']
                try:
                    if not future.result():
                        waiting.append(job)
                    failures.pop(name, None)
                except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as exc:
                    failures[name] = failures.get(name, 0) + 1
                    if failures[name] < 5:
                        waiting.append(job)
                    else:
                        rows[name]['collection_error'] = str(exc)
                        save_json(manifest, rows)
                        print(f'{name}: collection paused after repeated errors', flush=True)
            if waiting:
                sleep(25)
    return any(row.get('start_error') or row.get('collection_error') for row in rows.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tasks', default=ROOT / 'build/benchmark-suite-v1', type=Path)
    parser.add_argument('--build', action='store_true', help='Build the packaged task directory if it is empty or missing.')
    parser.add_argument('--env-file', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--config', type=Path, default=DEFAULT_CONFIG)
    parser.add_argument('--provider', choices=('both', 'local', 'modal'), default='both')
    parser.add_argument('--model', action='append', help='Select specific model IDs from the manifest.')
    parser.add_argument('--label', default='vb-suite-v1')
    parser.add_argument('--valk-profile', default='vals')
    parser.add_argument('--modal-environment', default='main')
    parser.add_argument('--modal-secret', default='modal-model-key')
    parser.add_argument('--uv-cache', default='/tmp/veritybench-uv')
    parser.add_argument('--docker-image', default=BASE_IMAGE)
    parser.add_argument('--local-workers', type=int, default=48)
    parser.add_argument('--provider-concurrency', type=int, default=8)
    parser.add_argument('--modal-concurrency', type=int, default=2)
    parser.add_argument('--retry-local-errors', action='store_true')
    parser.add_argument('--retry-modal-errors', action='store_true')
    parser.add_argument('--dry-run', action='store_true', help='Check the pinned scope without starting any episodes.')
    args = parser.parse_args()
    args.tasks, args.output = args.tasks.resolve(), args.output.resolve()
    if min(args.local_workers, args.provider_concurrency, args.modal_concurrency) < 1:
        parser.error('Concurrency must be positive.')
    local = args.provider in {'both', 'local'}
    modal = args.provider in {'both', 'modal'}
    if local and not args.dry_run:
        if args.env_file is None or not args.env_file.is_file():
            parser.error('Pass --env-file for local model routes.')
        args.env_file = args.env_file.resolve()
    config = read_json(args.config)
    if args.model:
        selected = set(args.model)
        active = [name for name, enabled in (('local', local), ('modal', modal)) if enabled]
        matching = {name: [job for job in config[name] if job['id'] in selected] for name in active}
        if {job['id'] for jobs in matching.values() for job in jobs} != selected:
            parser.error('At least one model is unavailable for the selected provider. See tools/suite-models.json.')
        config = {**config, 'local': matching.get('local', []), 'modal': matching.get('modal', [])}
        local, modal = bool(config['local']), bool(config['modal'])
    if args.build and (not args.tasks.exists() or not any(args.tasks.iterdir())):
        if __package__:
            from .build_benchmark_tasks import package_benchmark
        else:
            from build_benchmark_tasks import package_benchmark
        package_benchmark(args.tasks)
    cases = inventory(args.tasks)
    valk = ['valk', '-p', args.valk_profile]
    remote = check_remote(valk, config, cases) if modal else None
    print(f'{len(cases)} cold-start tasks, {len(config["local"]) if local else 0} local model routes, '
          f'{len(config["modal"]) if modal else 0} Modal routes', flush=True)
    if args.dry_run:
        return
    args.output.mkdir(parents=True, exist_ok=True)
    with ExitStack() as locks:
        for provider, enabled in (('local', local), ('modal', modal)):
            if not enabled:
                continue
            lock = locks.enter_context((args.output / f'.{provider}.lock').open('a'))
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                parser.error(f'Another process is already running the {provider} part of this sweep.')
        execute(args, config, cases, remote, local, modal, valk)


def execute(args, config, cases, remote, local, modal, valk):
    plan = args.output / '.suite-plan.lock'
    with plan.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        suite_file = args.output / 'suite.json'
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        if suite_file.is_file():
            previous = read_json(suite_file)
            if previous['config'] != config or previous['cases'] != cases or previous.get('label') != args.label:
                raise ValueError('The output directory belongs to a different dataset, configuration or run label.')
            remote = remote or previous.get('hosted_task_digests')
            revision = previous['source_revision']
        save_json(suite_file, {'config': config, 'cases': cases, 'hosted_task_digests': remote,
                               'source_revision': revision, 'label': args.label})
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = []
        if local:
            tasks.append(pool.submit(run_local, args, config, cases))
        if modal:
            tasks.append(pool.submit(hosted, args, config, cases, valk))
        for task in tasks:
            if task.result():
                print('Some routes need inspection. See the saved status files.', flush=True)
    if __package__:
        from .report_suite import report
    else:
        from report_suite import report
    with plan.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        report(args.output)


if __name__ == '__main__':
    main()
