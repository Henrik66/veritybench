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
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'agent'))
sys.path.insert(0, str(ROOT))
from grader.grade import grade, write_outputs  # noqa: E402
from seller.run import read_practice  # noqa: E402
from seller.runner import PRACTICE_INSTRUCTION, evaluate, write_json  # noqa: E402
from simulator import Simulator  # noqa: E402
from tools.profit_score import grade_profit  # noqa: E402

KEY_NAMES = {'openai': 'OPENAI_API_KEY', 'anthropic': 'ANTHROPIC_API_KEY',
             'google': 'GOOGLE_API_KEY', 'bedrock': 'AWS_BEARER_TOKEN_BEDROCK'}
TOKEN_SCALE = Decimal(1_000_000)
SLOTS = {name: BoundedSemaphore(3) for name in KEY_NAMES}
ADAPTIVE_CLAUDE = {'claude-fable-5-2', 'claude-opus-5-5', 'claude-sonnet-5-5', 'claude-haiku-5-5'}
ERGO_PROFILES = {'us.amazon.ergo-1.0', 'global.amazon.ergo-1.0'}
GOOGLE_ACTION_SCHEMA = {
    'type': 'object',
    'properties': {'tool': {'type': 'string'}, 'args': {'type': 'object', 'additionalProperties': True}},
    'required': ['tool', 'args'],
    'additionalProperties': False,
}
GOOGLE_NOTES_SCHEMA = {
    'type': 'object', 'properties': {'notes': {'type': 'string'}},
    'required': ['notes'], 'additionalProperties': False,
}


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


def prepare(provider, model, region, messages, max_tokens, *, claude_effort=None):
    instructions = '\n\n'.join(m['content'] for m in messages if m['role'] == 'system')
    turns = []
    for message in (m for m in messages if m['role'] != 'system'):
        role, content = message['role'], message['content'] or '{}'
        if turns and turns[-1]['role'] == role:
            turns[-1]['content'] += '\n\n' + content
        else:
            turns.append({'role': role, 'content': content})
    if provider == 'openai':
        turns[-1]['content'] += '\n\nRespond with exactly one JSON object.'
        return 'https://api.openai.com/v1/responses', {
            'model': model, 'instructions': instructions, 'input': turns, 'store': False,
            'service_tier': 'default', 'max_output_tokens': max_tokens,
            'reasoning': {'effort': 'low'}, 'text': {'format': {'type': 'json_object'}},
        }
    if provider == 'anthropic':
        body = {
            'model': model, 'system': instructions, 'messages': turns, 'max_tokens': max_tokens,
        }
        if claude_effort:
            body['output_config'] = {'effort': claude_effort}
        return 'https://api.anthropic.com/v1/messages', body
    if provider == 'google':
        url = 'https://generativelanguage.googleapis.com/v1beta/models/' + quote(model, safe='') + ':generateContent'
        schema = GOOGLE_NOTES_SCHEMA if instructions == PRACTICE_INSTRUCTION else GOOGLE_ACTION_SCHEMA
        return url, {
            'systemInstruction': {'parts': [{'text': instructions}]},
            'contents': [{'role': 'model' if turn['role'] == 'assistant' else 'user',
                          'parts': [{'text': turn['content']}]} for turn in turns],
            'generationConfig': {'maxOutputTokens': max_tokens, 'responseMimeType': 'application/json',
                                 'responseJsonSchema': schema,
                                 'thinkingConfig': {'thinkingLevel': 'LOW'}},
        }
    if not re.fullmatch(r'[a-z0-9-]{4,30}', region):
        raise ValueError('Invalid AWS_REGION.')
    url = f'https://bedrock-runtime.{region}.amazonaws.com/model/{quote(model, safe="")}/converse'
    return url, {
        'system': [{'text': instructions}],
        'messages': [{'role': turn['role'], 'content': [{'text': turn['content']}]} for turn in turns],
        'inferenceConfig': {'maxTokens': max_tokens},
    }


def parse(provider, payload):
    if provider == 'openai':
        blocks = [c for item in payload.get('output', []) if item.get('type') == 'message'
                  for c in item.get('content', []) if c.get('type') == 'output_text']
        usage = payload.get('usage') or {}
        return blocks, usage.get('input_tokens'), usage.get('output_tokens'), usage.get('input_tokens_details', {}).get('cached_tokens')
    if provider == 'anthropic':
        blocks = [c for c in payload.get('content', []) if c.get('type') == 'text']
        usage = payload.get('usage') or {}
        input_tokens = usage.get('input_tokens')
        cached = usage.get('cache_read_input_tokens', 0)
        if input_tokens is not None:
            input_tokens += cached + usage.get('cache_creation_input_tokens', 0)
        return blocks, input_tokens, usage.get('output_tokens'), cached
    if provider == 'google':
        blocks = [p for c in payload.get('candidates', [])[:1] for p in c.get('content', {}).get('parts', [])
                  if not p.get('thought')]
        usage = payload.get('usageMetadata') or {}
        input_tokens = usage.get('promptTokenCount')
        output_tokens = usage.get('candidatesTokenCount', 0) + usage.get('thoughtsTokenCount', 0) if usage else None
        return blocks, input_tokens, output_tokens, usage.get('cachedContentTokenCount')
    blocks = payload.get('output', {}).get('message', {}).get('content', [])
    usage = payload.get('usage') or {}
    cached = usage.get('cacheReadInputTokens', 0)
    input_tokens = usage.get('inputTokens')
    if input_tokens is not None:
        input_tokens += cached + usage.get('cacheWriteInputTokens', 0)
    return blocks, input_tokens, usage.get('outputTokens'), cached


class InferenceError(RuntimeError):
    pass


class LocalModel:
    def __init__(self, candidate, settings, budget, max_tokens, request_timeout):
        self.provider, self.name = candidate['provider'], candidate['id']
        self.key = settings[KEY_NAMES[self.provider]]
        self.region = settings.get('AWS_REGION', 'us-east-1')
        self.budget, self.max_tokens = budget, max_tokens
        self.request_timeout = request_timeout
        self.claude_effort = candidate.get('claude_effort', 'low' if self.name in ADAPTIVE_CLAUDE else None)
        self.input_price, self.output_price = (Decimal(str(candidate[name])) for name in ('input_price', 'output_price'))
        self.cost = Decimal(0)
        self.usage = {'requests': 0, 'successful_requests': 0, 'input_tokens': 0, 'output_tokens': 0,
                      'cached_input_tokens': 0, 'uncached_price_estimate_usd': 0.0, 'requests_detail': []}

    def amount(self, input_tokens, output_tokens):
        return (input_tokens * self.input_price + output_tokens * self.output_price) / TOKEN_SCALE

    def __call__(self, messages):
        is_practice = messages[0]['content'] == PRACTICE_INSTRUCTION
        needs_reasoning_room = self.name in ERGO_PROFILES or (is_practice and self.claude_effort)
        max_tokens = max(self.max_tokens, 8192) if needs_reasoning_room else self.max_tokens
        url, body = prepare(self.provider, self.name, self.region, messages, max_tokens, claude_effort=self.claude_effort)
        data = json.dumps(body, ensure_ascii=False).encode()
        # Treat each UTF-8 byte as a token when reserving the next request.
        # Gemini's thinking can be billed separately from visible generation.
        thought_reserve = 8192 if self.provider == 'google' else 0
        reserve = self.amount(len(data) + 512, max_tokens + thought_reserve)
        request = Request(url, data=data, headers={'Content-Type': 'application/json'})
        if self.provider == 'anthropic':
            request.add_unredirected_header('x-api-key', self.key)
            request.add_header('anthropic-version', '2023-06-01')
        elif self.provider == 'google':
            request.add_unredirected_header('x-goog-api-key', self.key)
        else:
            request.add_unredirected_header('Authorization', 'Bearer ' + self.key)
        for attempt in range(3):
            if self.cost + reserve > self.budget:
                raise InferenceError('The per-task spend allocation was reached before the next model call.')
            self.usage['requests'] += 1
            started = monotonic()
            try:
                with SLOTS[self.provider]:
                    with urlopen(request, timeout=self.request_timeout) as response:
                        payload = json.load(response)
            except HTTPError as error:
                text = error.read(2048).decode('utf-8', 'replace').replace(self.key, '[redacted]')
                self.observe(started, error.code, note=text[:240])
                if error.code >= 500:
                    self.charge(reserve)
                if error.code in {429, 500, 502, 503, 504, 529} and attempt < 2 and 'insufficient_quota' not in text:
                    sleep(3 * (attempt + 1))
                    continue
                raise InferenceError(f'{self.provider} HTTP {error.code}: {text[:260]}') from error
            except (URLError, TimeoutError, ValueError) as error:
                self.charge(reserve)
                self.observe(started, 'connection_or_response_error')
                raise InferenceError(f'{self.provider} connection or response error.') from error
            blocks, input_tokens, output_tokens, cached = parse(self.provider, payload)
            self.usage['successful_requests'] += 1
            self.usage['input_tokens'] += input_tokens or 0
            self.usage['output_tokens'] += output_tokens or 0
            self.usage['cached_input_tokens'] += cached or 0
            self.charge(self.amount(input_tokens, output_tokens) if input_tokens is not None and output_tokens is not None else reserve)
            detail = {'input_tokens': input_tokens, 'output_tokens': output_tokens, 'cached_input_tokens': cached}
            if self.provider == 'google':
                candidates = payload.get('candidates', [])
                detail['finish_reason'] = candidates[0].get('finishReason') if candidates else None
            self.observe(started, 200, **detail)
            return ''.join(block.get('text', '') for block in blocks) or '{}'

    def charge(self, amount):
        self.cost += amount
        self.usage['uncached_price_estimate_usd'] = float(self.cost)

    def observe(self, started, status, **detail):
        self.usage['requests_detail'].append({'status': status, 'elapsed_seconds': round(monotonic() - started, 3), **detail})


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
            model = LocalModel(route, settings, remaining, max_tokens, request_timeout)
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
