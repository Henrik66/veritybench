import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class ChatModel:
    def __init__(self, model, base_url, api_key):
        parsed = urlsplit(base_url)
        if (
            parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None
            or parsed.query or parsed.fragment
        ):
            raise ValueError('Set an HTTPS model base URL without credentials or query parameters.')
        if not api_key:
            raise ValueError('OPENAI_API_KEY is missing. Map the model credential into the run.')
        self.model = model
        self.url = f'{base_url.rstrip("/")}/chat/completions'
        self.api_key = api_key

    def __call__(self, messages):
        data = json.dumps({
            'model': self.model,
            'messages': messages,
            'max_completion_tokens': 4096,
            'reasoning_effort': 'low',
            'response_format': {'type': 'json_object'},
        }).encode('utf-8')
        request = Request(self.url, data=data, headers={'Content-Type': 'application/json'})
        request.add_unredirected_header('Authorization', f'Bearer {self.api_key}')

        delays = (5, 10, 20, 40)
        for attempt in range(len(delays) + 1):
            try:
                with urlopen(request, timeout=45) as response:
                    choice = json.load(response)['choices'][0]
                content = choice['message'].get('content')
                if choice.get('finish_reason') == 'length' and not content:
                    raise RuntimeError('Model reached its completion token limit before returning JSON.')
                return content if isinstance(content, str) else ''
            except HTTPError as error:
                if (error.code != 429 and error.code < 500) or attempt == len(delays):
                    raise RuntimeError(http_error_message(error)) from error
                retry_after = error.headers.get('Retry-After', '') if error.headers else ''
                delay = int(retry_after) if re.fullmatch(r'[0-9]{1,4}', retry_after) else 0
                if delay > 90:
                    raise RuntimeError(f'{http_error_message(error)} Retry requested in {delay} seconds.') from error
                time.sleep(max(delay, delays[attempt]))
            except (URLError, TimeoutError) as error:
                # A timed-out request may already have reached the provider.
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
