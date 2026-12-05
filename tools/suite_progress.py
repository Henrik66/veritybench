"""Serve a read-only, local progress view for a VerityBench run."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path

if __package__:
    from .run_suite import DEFAULT_CONFIG, ROOT, hosted_recoveries, local_episode_folder, read_json
else:
    from run_suite import DEFAULT_CONFIG, ROOT, hosted_recoveries, local_episode_folder, read_json


def read(path, default=None):
    try:
        return read_json(path)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def snapshot(output, defaults, expected):
    suite = read(output/'suite.json', {})
    config = suite.get('config', defaults)
    cases = list(suite.get('cases', expected))
    shard = read(output/'google-shard.json', {})
    speed_up = read(output/'local-speed-up.json', {})
    rows = []
    for job in config['local']:
        progress = {'scored': 0, 'active': 0, 'errors': 0, 'checked': 0}
        scores = []
        for case in cases:
            path = local_episode_folder(output, case, job, shard, speed_up)
            summary = read(path/'summary.json')
            if summary is not None:
                progress['checked'] += 1
                if summary.get('score') is not None:
                    scores.append(summary['score'])
                    progress['scored'] += 1
                else:
                    progress['errors'] += 1
            elif any(path.glob('*/run.json')):
                progress['active'] += 1
        status = 'Complete' if progress['scored'] == len(cases) else 'Needs attention' if progress['checked'] == len(cases) else (
            'Running' if progress['active'] or progress['checked'] else 'Queued')
        rows.append({'model': job['id'], 'route': 'Docker', 'status': status, **progress,
                     'mean': sum(scores)/len(scores) if len(scores) == len(cases) else None})
    manifest = read(output/'hosted-runs.json', {})
    for job in config['modal']:
        item = manifest.get(job['id'], {})
        folder = output/'modal'/job['slug']
        raw = read(folder/'progress.json', {})
        collected = read(folder/'collected.json', {})
        breakdown = raw.get('task_breakdown') or {}
        counts = {name.lower(): value for name, value in breakdown.items()} if isinstance(breakdown, dict) else {}
        errors = counts.get('error', 0)
        scored = min(len(cases), counts.get('finished', raw.get('finished_tasks', 0) - errors))
        active = sum(counts.get(name, 0) for name in ('building', 'in_progress', 'evaluating'))
        recoveries = hosted_recoveries(output, job)
        scores = {}
        if collected:
            for case in cases:
                audit = read(folder/case/'verifier_output/verifier/audit.json', {})
                if audit.get('reward') is not None and 'error' not in audit:
                    scores[case] = audit['reward']
            scored = len(scores)
        for case, (_, recovery) in recoveries.items():
            if case in scores or case not in cases:
                continue
            if recovery['status'] == 'finished':
                scores[case] = recovery['score']
                scored += 1
                errors = max(0, errors-1)
            elif recovery['status'] == 'running':
                active += 1
                errors = max(0, errors-1)
        status = 'Complete' if collected and scored == len(cases) else (
            'Running' if collected and active else 'Needs attention' if collected or item.get('start_error') or item.get('collection_error') else (
                'Running' if item.get('run_id') else 'Queued'))
        rows.append({'model': job['id'], 'route': 'Valkyrie · Modal', 'status': status, 'scored': scored,
                     'active': active, 'errors': errors, 'run_id': item.get('run_id'),
                     'mean': sum(scores.values())/len(scores) if status == 'Complete' else None})
    external = read(output/'external-status.json', {})
    for job in config.get('external_models', []):
        result = external.get(job['id'], {})
        if result.get('status', 'excluded') == 'excluded':
            continue
        rows.append({'model': job['id'], 'route': 'Devin', 'status': result.get('display_status', 'Unavailable'),
                     'scored': 0, 'active': 0, 'errors': 0, 'mean': None})
    exported = read(output/'results.json', {}).get('statistics', {})
    ready = exported.get('scored_episodes', 0) > 0 and exported['scored_episodes'] == exported.get('planned_episodes')
    return {'dataset': config['dataset'], 'task_count': len(cases), 'models': rows,
            'results_ready': ready}


def serve(output, task_folder, config, port):
    defaults = read_json(config)
    expected = [path.name for path in sorted(task_folder.iterdir()) if (path/'environment/scenario.json').is_file()]
    if not expected:
        raise ValueError('The task folder does not contain any packaged cases.')
    page = (ROOT/'tools/suite-progress.html').read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/':
                self.send_body(page, 'text/html; charset=utf-8')
            elif self.path == '/progress.json':
                data = json.dumps(snapshot(output, defaults, expected)).encode()
                self.send_body(data, 'application/json; charset=utf-8')
            elif self.path == '/results.json' and (output/'results.json').is_file():
                self.send_body((output/'results.json').read_bytes(), 'application/json; charset=utf-8')
            else:
                self.send_error(404)

        def send_body(self, content, media_type):
            self.send_response(200)
            self.send_header('Content-Type', media_type)
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, format, *args):
            pass

    with ThreadingHTTPServer(('127.0.0.1', port), Handler) as server:
        print(f'VerityBench progress at http://127.0.0.1:{port}/', flush=True)
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--tasks', required=True, type=Path)
    parser.add_argument('--config', type=Path, default=DEFAULT_CONFIG)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    serve(args.output.resolve(), args.tasks.resolve(), args.config.resolve(), args.port)


if __name__ == '__main__':
    main()
