"""Native inference APIs shared by the local and hosted seller."""

from decimal import Decimal
import json
import re
from threading import BoundedSemaphore
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from .runner import PRACTICE_INSTRUCTION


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


class ProviderModel:
    def __init__(self, candidate, settings, budget, max_tokens, request_timeout, *, log_connection=False):
        self.provider, self.name = candidate['provider'], candidate['id']
        self.key = settings[KEY_NAMES[self.provider]]
        self.region = settings.get('AWS_REGION', 'us-east-1')
        self.budget, self.max_tokens = budget, max_tokens
        self.request_timeout = request_timeout
        self.log_connection = log_connection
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
            message = ''.join(block.get('text', '') for block in blocks)
            if self.log_connection and self.usage['successful_requests'] == 1 and message:
                print(f'Connected to {self.provider} model API.', flush=True)
            return message or '{}'

    def charge(self, amount):
        self.cost += amount
        self.usage['uncached_price_estimate_usd'] = float(self.cost)

    def observe(self, started, status, **detail):
        self.usage['requests_detail'].append({'status': status, 'elapsed_seconds': round(monotonic() - started, 3), **detail})
