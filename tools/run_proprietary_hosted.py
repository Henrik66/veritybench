"""Run the proprietary-model lineup through Valkyrie on the published suite."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
import fcntl
from pathlib import Path
import re
import subprocess
from time import sleep

if __package__:
    from .report_suite import report
    from .run_local_models import KEY_NAMES, read_settings
    from .run_suite import DEFAULT_CONFIG, ROOT, TERMINAL, check_remote, cli_json, hosted, inventory, read_json, redact, save_json
else:
    from report_suite import report
    from run_local_models import KEY_NAMES, read_settings
    from run_suite import DEFAULT_CONFIG, ROOT, TERMINAL, check_remote, cli_json, hosted, inventory, read_json, redact, save_json


def confirm_routes(valk, probes):
    if len(probes) != len(KEY_NAMES) or {probe['provider'] for probe in probes} != KEY_NAMES.keys():
        raise ValueError('Expected one hosted check per proprietary inference provider.')

    def inspect(probe):
        provider = probe['provider']
        run_id = probe['run_id']
        run = cli_json(valk + ['run', 'show', run_id, '--json'])['run']
        state = run['details']
        result = subprocess.run(valk + ['run', 'logs', run_id, '--task-id', probe['case_id']],
                                capture_output=True, text=True, timeout=30)
        if state['status'] in TERMINAL and state['task_breakdown'].get('FINISHED') != 1:
            raise RuntimeError(f'{provider} hosted check failed: {redact(result.stdout).splitlines()[-1:]}')
        if state['total_tasks'] != 1 or run.get('label') != probe['label']:
            raise ValueError(f'{provider}: the hosted check has different settings.')
        if state['task_breakdown'].get('FINISHED') == 1 or f'Connected to {provider} model API.' in result.stdout:
            print(f'{provider}: hosted inference connection verified', flush=True)
            return run['executor_artifact_digest']
        return None

    digests = set()
    pending = probes
    with ThreadPoolExecutor(max_workers=4) as pool:
        while pending:
            results = list(pool.map(inspect, pending))
            digests.update(digest for digest in results if digest)
            pending = [probe for probe, digest in zip(pending, results) if digest is None]
            if pending:
                sleep(8)
    if len(digests) != 1:
        raise ValueError('The hosted checks did not use the same Valkyrie executor.')
    return digests.pop()


def hosted_job(job, config, args, region):
    route = job['routes'][0]
    provider = route['provider']
    return {**job, 'native_api': {
        'secret_mapping': [KEY_NAMES[provider], f'veritybench-proprietary-{provider}'],
        'concurrency': args.anthropic_concurrency if provider == 'anthropic' else args.modal_concurrency,
        'kwargs': {'inference_provider': provider, 'route_model': route['id'], 'aws_region': region,
                   'feedback_mode': job['mode'], 'practice_used': 'false',
                   'request_timeout': 90, 'completion_tokens': config['completion_tokens'],
                   'token_budget_cents': int(100 * Decimal(str(job['budget']))),
                   'input_price': route['input_price'], 'output_price': route['output_price']},
    }}


def execute(args):
    valk = ['valk', '-p', args.valk_profile]
    orgs = cli_json(valk + ['org', 'list', '--json'])
    if [row['id'] for row in orgs['organizations'] if row['current']] != [args.organization]:
        raise ValueError('Select the Valkyrie organization that owns the published agent and secrets.')
    suite_file = args.output/'suite.json'
    if suite_file.is_file():
        suite = read_json(suite_file)
        config, cases = suite['config'], suite['cases']
        if suite['label'] != args.label or suite['organization'] != args.organization or config['agent'] != args.agent:
            raise ValueError('The output directory belongs to a different hosted sweep.')
    else:
        config = read_json(DEFAULT_CONFIG)
        region = read_settings(args.env_file).get('AWS_REGION', 'us-east-1')
        if not re.fullmatch(r'[a-z0-9-]{4,30}', region):
            raise ValueError('Invalid AWS_REGION.')
        jobs = [hosted_job(job, config, args, region) for job in config['local']]
        cases = inventory(args.tasks)
        remote = check_remote(valk, config, cases)
        original = read_json(ROOT/'run-output/veritybench-v1/suite.json')
        if original['cases'] != cases or original['hosted_task_digests'] != remote:
            raise ValueError('The proprietary rerun must use the same tasks as the original suite.')
        executor = confirm_routes(valk, read_json(args.output/'probe-runs.json'))
        config.update(agent=args.agent, agent_sha256=executor, agent_release=args.agent,
                      modal=jobs, local=[], external_models=[])
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        save_json(suite_file, {'config': config, 'cases': cases, 'hosted_task_digests': remote,
                               'source_revision': revision, 'organization': args.organization, 'label': args.label})
    print(f'{len(config["modal"])} models × {len(cases)} tasks through Valkyrie', flush=True)
    args.retry_modal_errors = False
    hosted(args, config, cases, valk)
    args.retry_modal_errors = True
    hosted(args, config, cases, valk)
    result = report(args.output)
    print(result['statistics'], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--env-file', required=True, type=Path)
    parser.add_argument('--tasks', default=ROOT/'tasks', type=Path)
    parser.add_argument('--agent', default='veritybench-native-seller')
    parser.add_argument('--label', default='vb-proprietary-v1')
    parser.add_argument('--valk-profile', default='vals')
    parser.add_argument('--organization', default='frontier-evals-7m43')
    parser.add_argument('--modal-concurrency', type=int, default=12)
    parser.add_argument('--anthropic-concurrency', type=int, default=8)
    args = parser.parse_args()
    if min(args.modal_concurrency, args.anthropic_concurrency) < 1:
        parser.error('Concurrency must be positive.')
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output/'.hosted-proprietary.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        execute(args)


if __name__ == '__main__':
    main()
