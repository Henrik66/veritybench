import argparse
import json
import os
from pathlib import Path

from simulator import FEEDBACK_MODES, Simulator

from .model import ChatModel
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('instruction', type=Path)
    parser.add_argument('--model', required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--feedback-mode', choices=FEEDBACK_MODES, default='outcome_only')
    parser.add_argument('--completion-tokens', type=int, default=4096)
    parser.add_argument('--request-bytes', type=int, default=0)
    parser.add_argument('--max-requests', type=int, default=0)
    parser.add_argument('--request-timeout', type=int, default=45)
    parser.add_argument('--scenario', type=Path, default=Path('scenario.json'))
    parser.add_argument('--out', type=Path, default=Path('/logs/revenue-benchmark'))
    args = parser.parse_args()

    try:
        scenario = json.loads(args.scenario.read_text(encoding='utf-8'))
        practice_paths = {mode: args.scenario.with_name(f'practice_{mode}.md') for mode in FEEDBACK_MODES}
        has_practice = any(path.is_file() for path in practice_paths.values())
        if has_practice and not all(path.is_file() for path in practice_paths.values()):
            raise ValueError('Package practice transcripts for both feedback modes.')
        practice = practice_paths[args.feedback_mode].read_text(encoding='utf-8') if has_practice else ''
        model = ChatModel(args.model, args.base_url, os.environ.get('OPENAI_API_KEY', ''),
                          completion_tokens=args.completion_tokens, request_bytes=args.request_bytes,
                          max_requests=args.max_requests, request_timeout=args.request_timeout)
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
