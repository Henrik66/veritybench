import argparse
from decimal import Decimal
import json
import os
from pathlib import Path

from simulator import FEEDBACK_MODES, Simulator

from .model import ChatModel
from .native import KEY_NAMES, ProviderModel
from .runner import evaluate


def simulator_for(scenario):
    if scenario.get('fixture_kind') == 'seller_smoke':
        # The previously published smoke dataset uses the original fixture keys.
        for product in scenario['catalog']:
            product['unit_cost_cents'] = product.pop('fulfillment_unit_cost_cents')
            product['capacity'] = product.pop('resources_per_unit')
        for account in scenario['accounts']:
            if account['public']['stage'] == 'open':
                account['public']['stage'] = 'discovery'
            buyer = account['buyer']
            buyer['must_have_features'] = buyer.pop('required_features')
            buyer['earliest_sign_at'] = buyer.pop('can_sign_at')
            buyer['disclosures'] = buyer.pop('answers')
    # Hold the scored environment fixed across the two practice conditions.
    return Simulator(scenario, feedback_mode='outcome_only')


def read_practice(scenario_path, mode, *, enabled=False):
    if not enabled:
        return ''
    paths = {condition: scenario_path.with_name(f'practice_{condition}.md') for condition in FEEDBACK_MODES}
    if not all(path.is_file() for path in paths.values()):
        raise ValueError('Practice requires a package with both feedback transcripts.')
    practice = paths[mode].read_text(encoding='utf-8')
    if not practice.strip():
        raise ValueError('The selected practice transcript is empty.')
    return practice


def make_model(args):
    if args.inference_provider == 'chat':
        return ChatModel(args.model, args.base_url, os.environ.get('OPENAI_API_KEY', ''),
                         completion_tokens=args.completion_tokens, request_bytes=args.request_bytes,
                         max_requests=args.max_requests, request_timeout=args.request_timeout,
                         token_budget_cents=args.token_budget_cents,
                         input_price=args.input_price, output_price=args.output_price)
    provider = args.inference_provider
    key = KEY_NAMES[provider]
    if not os.environ.get(key):
        raise ValueError(f'{key} is missing. Map the model credential into the run.')
    candidate = {'provider': provider, 'id': args.route_model or args.model,
                 'input_price': args.input_price, 'output_price': args.output_price}
    settings = {key: os.environ[key], 'AWS_REGION': args.aws_region}
    return ProviderModel(candidate, settings, Decimal(args.token_budget_cents) / 100,
                         args.completion_tokens, args.request_timeout, log_connection=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('instruction', type=Path)
    parser.add_argument('--model', required=True)
    parser.add_argument('--base-url', default='')
    parser.add_argument('--inference-provider', choices=('chat', *KEY_NAMES), default='chat')
    parser.add_argument('--route-model', default='')
    parser.add_argument('--aws-region', default='us-east-1')
    parser.add_argument('--feedback-mode', choices=FEEDBACK_MODES, default='outcome_only')
    parser.add_argument('--practice-used', type=str.lower, choices=('true', 'false'), default='false')
    parser.add_argument('--completion-tokens', type=int, default=4096)
    parser.add_argument('--request-bytes', type=int, default=0)
    parser.add_argument('--max-requests', type=int, default=0)
    parser.add_argument('--request-timeout', type=int, default=45)
    parser.add_argument('--token-budget-cents', type=int, default=0)
    parser.add_argument('--input-price', type=float, default=0.0)
    parser.add_argument('--output-price', type=float, default=0.0)
    parser.add_argument('--scenario', type=Path, default=Path('scenario.json'))
    parser.add_argument('--out', type=Path, default=Path('/logs/revenue-benchmark'))
    args = parser.parse_args()

    try:
        scenario = json.loads(args.scenario.read_text(encoding='utf-8'))
        practice = read_practice(args.scenario, args.feedback_mode, enabled=args.practice_used == 'true')
        model = make_model(args)
        evaluate(
            scenario=scenario,
            practice=practice,
            instruction=args.instruction.read_text(encoding='utf-8'),
            simulator=simulator_for(scenario),
            model=model,
            model_name=args.model,
            feedback_mode=args.feedback_mode,
            output=args.out,
        )
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        error_path = os.environ.get('VALKYRIE_ERROR_PATH')
        if error_path:
            Path(error_path).write_text(f'{error}\n', encoding='utf-8')
        raise SystemExit(str(error)) from error


if __name__ == '__main__':
    main()
