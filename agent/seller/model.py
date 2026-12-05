import json
import math
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class ChatModel:
    def __init__(self, model, base_url, api_key, *, completion_tokens=4096, request_bytes=0,
                 max_requests=0, request_timeout=45, token_budget_cents=0, input_price=0.0, output_price=0.0):
        parsed = urlsplit(base_url)
        if (
            parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None
            or parsed.query or parsed.fragment
        ):
            raise ValueError('Set an HTTPS model base URL without credentials or query parameters.')
        if not api_key:
            raise ValueError('OPENAI_API_KEY is missing. Map the model credential into the run.')
        if completion_tokens < 1 or min(request_bytes, max_requests) < 0:
            raise ValueError('Model token limit must be positive and request limits cannot be negative.')
        if request_timeout < 1:
            raise ValueError('Model request timeout must be positive.')
        if token_budget_cents < 0 or any(not math.isfinite(price) or price < 0 for price in (input_price, output_price)):
            raise ValueError('Model budget and token prices must be nonnegative and finite.')
        if token_budget_cents and not (input_price and output_price):
            raise ValueError('A model budget requires prices for both input and output tokens.')
        self.model = model
        self.url = f'{base_url.rstrip("/")}/chat/completions'
        self.api_key = api_key
        self.completion_tokens = completion_tokens
        self.request_bytes = request_bytes
        self.max_requests = max_requests
        self.request_timeout = request_timeout
        self.token_budget = token_budget_cents / 100
        self.input_price = input_price
        self.output_price = output_price
        self.usage = {'requests': 0, 'successful_requests': 0, 'input_tokens': 0, 'output_tokens': 0}
        if self.token_budget:
            self.usage['estimated_token_cost_usd'] = 0.0

    def token_cost(self, input_tokens, output_tokens):
        return (input_tokens * self.input_price + output_tokens * self.output_price) / 1_000_000

    def charge(self, reserve):
        if self.token_budget:
            self.usage['estimated_token_cost_usd'] += reserve

    def __call__(self, messages):
        data = json.dumps({
            'model': self.model,
            'messages': messages,
            'max_completion_tokens': self.completion_tokens,
            'reasoning_effort': 'low',
            'response_format': {'type': 'json_object'},
        }).encode('utf-8')
        if self.request_bytes and len(data) > self.request_bytes:
            raise RuntimeError('Model request exceeded the configured size limit.')
        # Reserve for the request at uncached rates before letting it reach the provider.
        reserve = self.token_cost(len(data) + 512, self.completion_tokens)
        request = Request(self.url, data=data, headers={'Content-Type': 'application/json'})
        request.add_unredirected_header('Authorization', f'Bearer {self.api_key}')

        delays = (5, 10, 20, 40)
        for attempt in range(len(delays) + 1):
            if self.max_requests and self.usage['requests'] >= self.max_requests:
                raise RuntimeError('Model requests exceeded the configured count limit.')
            if self.token_budget and self.usage['estimated_token_cost_usd'] + reserve > self.token_budget:
                raise RuntimeError('The model token spend allocation was reached.')
            self.usage['requests'] += 1
            try:
                with urlopen(request, timeout=self.request_timeout) as response:
                    try:
                        result = json.load(response)
                    except ValueError:
                        self.charge(reserve)
                        raise
                self.usage['successful_requests'] += 1
                usage = result.get('usage') or {}
                input_tokens = usage.get('prompt_tokens')
                output_tokens = usage.get('completion_tokens')
                self.usage['input_tokens'] += input_tokens or 0
                self.usage['output_tokens'] += output_tokens or 0
                measured = all(type(value) is int and value >= 0 for value in (input_tokens, output_tokens))
                self.charge(self.token_cost(input_tokens, output_tokens) if measured else reserve)
                choice = result['choices'][0]
                content = choice['message'].get('content')
                if choice.get('finish_reason') == 'length' and not content:
                    raise RuntimeError('Model reached its completion token limit before returning JSON.')
                return content if isinstance(content, str) else ''
            except HTTPError as error:
                if error.code >= 500:
                    self.charge(reserve)
                if (error.code != 429 and error.code < 500) or attempt == len(delays):
                    raise RuntimeError(http_error_message(error)) from error
                retry_after = error.headers.get('Retry-After', '') if error.headers else ''
                delay = int(retry_after) if re.fullmatch(r'[0-9]{1,4}', retry_after) else 0
                if delay > 90:
                    raise RuntimeError(f'{http_error_message(error)} Retry requested in {delay} seconds.') from error
                time.sleep(max(delay, delays[attempt]))
            except (URLError, TimeoutError) as error:
                # A timed-out request may already have reached the provider.
                self.charge(reserve)
                raise RuntimeError('Model API could not be reached or timed out.') from error
            except (IndexError, KeyError, TypeError, ValueError, AttributeError) as error:
                raise RuntimeError('Model API returned an invalid chat response.') from error


def http_error_message(error):
    # Keep the provider's machine-readable category without exposing response text.
    try:
        code = json.loads(error.read(8192))['error']['code']
    except (OSError, ValueError, KeyError, TypeError):
        code = None
    suffix = f' ({code})' if isinstance(code, str) and re.fullmatch(r'[a-z0-9_]{1,60}', code) else ''
    return f'Model API returned HTTP {error.code}{suffix}.'
