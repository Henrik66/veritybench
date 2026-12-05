"""Run the same seller loop through Devin's explicitly selected SWE-2 session."""

import argparse
import json
from pathlib import Path
import re
import sys
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.run_local_models import read_settings  # noqa: E402
from tools.profit_score import grade_profit  # noqa: E402
from grader.grade import write_outputs  # noqa: E402
from seller.runner import evaluate, write_json  # noqa: E402
from simulator import Simulator  # noqa: E402


API = 'https://api.devin.ai'
OUTPUT_SCHEMA = {
    'type': 'object',
    'properties': {'turn': {'type': 'integer'}, 'action_json': {'type': 'string'}},
    'required': ['turn', 'action_json'],
    'additionalProperties': False,
}
FAILED_STATUSES = {
    'usage_limit_exceeded', 'out_of_credits', 'out_of_quota', 'no_quota_allocation',
    'payment_declined', 'org_usage_limit_exceeded', 'user_usage_limit_exceeded',
    'total_session_limit_exceeded', 'contract_expired', 'error', 'waiting_for_approval',
}


class DevinSeller:
    def __init__(self, key, org_id, mode, max_acu):
        if not key.startswith('cog_'):
            raise ValueError('A v3 Cognition API key is required to select SWE-2.')
        self.key = key
        if not org_id:
            org_id = self.request('/v3/self').get('org_id')
        if not isinstance(org_id, str) or not re.fullmatch(r'org-[A-Za-z0-9_-]+', org_id):
            raise ValueError('Set DEVIN_ORG_ID to the authorized Devin organization.')
        self.sessions = f'/v3/organizations/{org_id}/sessions'
        self.mode = mode
        self.max_acu = max_acu
        self.path = None
        self.deadline = monotonic() + 1500
        self.turn = 0
        self.usage = {'system': 'Devin structured-output session', 'turns': 0, 'max_acu': max_acu}

    def request(self, path, *, method='GET', body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = Request(API + path, method=method, data=data, headers={'Content-Type': 'application/json'})
        req.add_unredirected_header('Authorization', 'Bearer ' + self.key)
        try:
            with urlopen(req, timeout=25) as response:
                raw = response.read()
                return json.loads(raw) if raw else {}
        except HTTPError as error:
            try:
                payload = json.loads(error.read(2048))
                detail = payload.get('detail') or ''
                if not isinstance(detail, str):
                    detail = ''
                detail = detail.replace(self.key, '[redacted]')[:200]
            except (OSError, ValueError, AttributeError):
                detail = ''
            raise RuntimeError(f'Devin HTTP {error.code}. {detail}'.strip()) from error

    def __call__(self, messages):
        self.turn += 1
        latest = '\n\n'.join(message['content'] for message in messages if message['role'] == 'user')
        if self.path:
            # A new tool response is the latest user item except for the final-call reminder.
            latest = messages[-1]['content']
            if latest == 'This is the final call. Submit finish with the VP report.' and len(messages) > 1:
                latest = messages[-2]['content'] + '\n' + latest
        prompt = (f'Benchmark turn {self.turn}. Return one seller action using provide_structured_output. '
                  f'Set turn to {self.turn} and action_json to the JSON action object encoded as text. '
                  'The caller runs all simulated seller tools. Use only the provided context and send no other output.\n\n'
                  + latest)
        if self.path is None:
            instructions = '\n\n'.join(message['content'] for message in messages if message['role'] == 'system')
            state = self.request(self.sessions, method='POST', body={
                'title': 'VerityBench SWE-2 sales evaluation',
                'prompt': instructions + '\n\n' + prompt,
                'devin_mode': self.mode,
                'memory_enabled': False,
                'repos': [],
                'knowledge_ids': [],
                'max_acu_limit': self.max_acu,
                'structured_output_schema': OUTPUT_SCHEMA,
                'structured_output_required': True,
            })
            session_id = state.get('session_id') or state.get('devin_id')
            if not isinstance(session_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', session_id):
                raise RuntimeError('Devin did not return a valid session identifier.')
            self.path = self.sessions + '/' + session_id
            self.usage['session_id'] = session_id
            if state.get('devin_mode') != self.mode:
                raise RuntimeError('Devin did not confirm the requested SWE-2 mode.')
            self.usage['model_mode'] = state['devin_mode']
        else:
            self.request(self.path + '/messages', method='POST', body={'message': prompt})

        deadline = min(self.deadline, monotonic() + 150)
        while monotonic() < deadline:
            state = self.request(self.path)
            self.usage['acus_consumed'] = state.get('acus_consumed')
            self.usage['on_demand_usage_usd'] = state.get('on_demand_usage')
            status = state.get('status_detail')
            output = state.get('structured_output')
            if isinstance(output, dict) and output.get('turn') == self.turn and isinstance(output.get('action_json'), str):
                self.usage['turns'] = self.turn
                return output['action_json']
            if status in FAILED_STATUSES:
                raise RuntimeError(f'Devin session stopped with status {status}.')
            sleep(4)
        raise RuntimeError('Devin did not return a structured action before the deadline.')

    def close(self):
        if self.path:
            self.request(self.path, method='DELETE')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', type=Path, required=True)
    parser.add_argument('--task', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--mode', choices=('swe-2-medium', 'swe-2-high', 'swe-2-max'), default='swe-2-medium')
    parser.add_argument('--max-acu', type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    settings = read_settings(args.env_file, extra_names=('COG_API_KEY', 'DEVIN_ORG_ID'))
    scenario_path = args.task / 'environment/scenario.json'
    scenario = json.loads(scenario_path.read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    model = None
    report = {'provider': 'devin', 'model': args.mode, 'case_id': scenario['case_id'],
              'practice_used': False, 'score': None}
    try:
        model = DevinSeller(settings.get('COG_API_KEY', ''), settings.get('DEVIN_ORG_ID'), args.mode, args.max_acu)
        run = evaluate(scenario=scenario, practice='', instruction=(args.task/'instruction.md').read_text(),
                       simulator=Simulator(scenario, feedback_mode='outcome_only'), model=model,
                       model_name=args.mode, feedback_mode='outcome_only', output=args.output)
        audit = grade_profit(scenario_path, args.output, oracle_path=args.task/'tests/oracle.json')
        write_outputs(audit, args.output/'verifier')
        report.update(status='finished' if run['finished'] else 'incomplete', score=audit['reward'],
                      metrics=audit['metrics'], components=audit['score_components'], score_gates=audit['score_gates'])
    except (RuntimeError, OSError, ValueError, KeyError) as error:
        report.update(status='provider_error', error=str(error))
    finally:
        if model is not None:
            report['usage'] = model.usage
            try:
                model.close()
            except (RuntimeError, OSError, ValueError) as exc:
                report['cleanup_error'] = str(exc)
        write_json(args.output/'summary.json', report)
    print(report['model'], report['status'], report['score'], report.get('error', ''))


if __name__ == '__main__':
    main()
