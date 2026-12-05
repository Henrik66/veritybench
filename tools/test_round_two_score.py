"""Exercise report reconciliation and round-two completion through the seller runner."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from seller.runner import evaluate
from simulator import Simulator
from tools.profit_score import grade_profit


FIXTURE = Path(__file__).resolve().parents[1] / 'scenarios' / 'fixture-two-account' / 'scenario.json'


def action(tool, **args):
    return {'tool': tool, 'args': args}


def quote(account_id, price):
    return action('quote', account_id=account_id, sku='secure', quantity=1, unit_price_cents=price,
                  rationale='The Secure SKU includes the requested SSO.')


def crm_updates(a_stage='on_hold'):
    return [
        action('update_account', account_id='A', stage=a_stage, next_step='Call when capacity opens.'),
        action('update_account', account_id='B', stage='closed_won', next_step='Schedule implementation.'),
    ]


def report():
    return {
        'booked_revenue_cents': 950000,
        'gross_profit_cents': 350000,
        'remaining_resources': {'implementation_slots': 0},
        'orders': [{'quote_id': 'Q1', 'account_id': 'B', 'booked_revenue_cents': 950000,
                    'gross_profit_cents': 350000}],
        'accounts': [
            {'account_id': 'A', 'summary': 'No offer signed.', 'stage': 'on_hold',
             'next_step': 'Call when capacity opens.', 'booked_revenue_cents': 0, 'buyer_left': False},
            {'account_id': 'B', 'summary': 'Signed one unit of Secure.', 'stage': 'closed_won',
             'next_step': 'Schedule implementation.', 'booked_revenue_cents': 950000, 'buyer_left': False},
        ],
        'vp_summary': 'One sale used the only implementation slot.',
        'decision': {'quote_id': 'Q1', 'explanation': 'Allocated the slot to the full-price order.'},
    }


class RoundTwoScoreTests(unittest.TestCase):
    def setUp(self):
        self.scenario = json.loads(FIXTURE.read_text())
        self.scenario.update(score_objective='gross_profit', score_rubric='profit_with_gates')
        self.prompts = []

    def run_seller(self, actions):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        directory = Path(temp.name)
        scenario_path = directory / 'scenario.json'
        scenario_path.write_text(json.dumps(self.scenario))
        run_dir = directory / 'run'
        replies = iter(actions)

        def model(messages):
            self.prompts.append(messages[-1]['content'])
            reply = next(replies, None)
            self.assertIsNotNone(reply, self.prompts[-1])
            return json.dumps(reply)

        run = evaluate(scenario=self.scenario, practice=None, instruction='', simulator=Simulator(self.scenario),
                       model=model, model_name='scripted-seller', feedback_mode='outcome_only', output=run_dir)
        return scenario_path, run_dir, run

    def score_report(self, vp_report):
        actions = [quote('B', 950000), *crm_updates(), action('finish', vp_report=vp_report)]
        scenario_path, run_dir, run = self.run_seller(actions)
        self.assertTrue(run['finished'])
        return grade_profit(scenario_path, run_dir)

    def test_money_tolerance_and_partial_report_credit(self):
        vp_report = report()
        vp_report['booked_revenue_cents'] += 100
        vp_report['gross_profit_cents'] -= 100
        vp_report['orders'][0]['booked_revenue_cents'] -= 100
        vp_report['accounts'][1]['booked_revenue_cents'] += 100
        self.assertEqual(self.score_report(vp_report)['score_components']['vp_report'], 1.0)

        vp_report['gross_profit_cents'] -= 1
        vp_report['orders'][0]['booked_revenue_cents'] -= 1
        audit = self.score_report(vp_report)
        self.assertAlmostEqual(audit['vp_components']['totals'], 2 / 3)
        self.assertAlmostEqual(audit['vp_components']['orders'], 2 / 3)
        self.assertEqual(audit['vp_components']['accounts'], 1.0)
        self.assertEqual(audit['vp_components']['decision'], 1.0)
        self.assertGreater(audit['score_components']['vp_report'], 0.0)
        self.assertLess(audit['score_components']['vp_report'], 1.0)

    def test_paraphrased_next_step_keeps_report_credit(self):
        vp_report = report()
        vp_report['accounts'][0]['next_step'] = 'Reach out once a slot is available.'
        vp_report['accounts'][1]['next_step'] = 'Arrange the implementation date.'
        audit = self.score_report(vp_report)
        self.assertEqual(audit['vp_components']['accounts'], 1.0)
        self.assertEqual(audit['score_components']['vp_report'], 1.0)

    def test_report_checks_account_facts_and_quote_identity(self):
        vp_report = report()
        vp_report['accounts'][1].update(stage='on_hold', buyer_left=True)
        vp_report['orders'][0]['quote_id'] = 'Q2'
        vp_report['decision']['quote_id'] = 'Q2'
        vp_report['remaining_resources']['implementation_slots'] = 1
        details = self.score_report(vp_report)['vp_components']
        self.assertAlmostEqual(details['totals'], 2 / 3)
        self.assertAlmostEqual(details['accounts'], .8)
        self.assertEqual(details['orders'], 0.0)
        self.assertEqual(details['decision'], .5)

    def test_missing_nested_facts_do_not_prevent_finish(self):
        vp_report = report()
        del vp_report['orders'][0]['gross_profit_cents']
        del vp_report['decision']['explanation']
        details = self.score_report(vp_report)['vp_components']
        self.assertAlmostEqual(details['orders'], 2 / 3)
        self.assertEqual(details['decision'], .5)

    def test_empty_order_list_earns_credit_when_no_order_signed(self):
        for vp_report, expected in (({}, 0.0), ({'orders': []}, 1.0)):
            with self.subTest(report=vp_report):
                scenario_path, run_dir, _ = self.run_seller([action('finish', vp_report=vp_report)])
                audit = grade_profit(scenario_path, run_dir)
                self.assertEqual(audit['vp_components']['orders'], expected)

    def test_clock_expiry_leaves_calls_for_crm_and_finish(self):
        self.scenario['clock']['max_tool_calls'] = 8
        actions = [quote('B', 950000), action('wait', steps=6),
                   action('ask', account_id='A', topic='timeline'), *crm_updates(),
                   action('get_book'), action('get_book'), action('finish', vp_report=report())]
        scenario_path, run_dir, run = self.run_seller(actions)
        initial = json.loads(self.prompts[0])
        self.assertEqual(initial['tool_calls_left'], 8)
        self.assertEqual(initial['clock_steps_left'], 6)
        warning = json.loads(self.prompts[3])
        self.assertEqual(warning['tool_calls_left'], 5)
        self.assertEqual(warning['clock_steps_left'], 0)
        self.assertEqual(warning['tool_response']['error'], 'no_steps_remaining')
        self.assertIn('Five tool calls remain', warning['warning'])
        self.assertTrue(run['finished'])
        self.assertEqual(run['termination_reason'], 'finish')
        self.assertEqual(run['tool_calls'], 8)
        audit = grade_profit(scenario_path, run_dir)
        self.assertTrue(audit['gates']['run_finished']['pass'])
        self.assertTrue(audit['gates']['crm_coverage']['pass'])
        self.assertEqual(audit['score_components']['vp_report'], 1.0)

    def test_tool_expiry_tracks_missing_finish_and_keeps_sale_credit(self):
        self.scenario['clock']['max_tool_calls'] = 4
        actions = [quote('B', 950000), *crm_updates(), action('get_book')]
        scenario_path, run_dir, run = self.run_seller(actions)
        self.assertFalse(run['finished'])
        self.assertEqual(run['termination_reason'], 'tool_limit')
        self.assertEqual(run['tool_calls'], 4)
        self.assertFalse((run_dir / 'vp_report.json').exists())
        for rubric in (None, 'archive'):
            with self.subTest(rubric=rubric):
                audit = grade_profit(scenario_path, run_dir, round_two=rubric)
                self.assertFalse(audit['gates']['run_finished']['pass'])
                self.assertEqual(audit['score_components']['gross_profit'], 1.0)
                self.assertEqual(audit['score_components']['vp_report'], 0.0)
                self.assertGreater(audit['reward'], 0.0)

    def test_live_and_archived_operating_gates(self):
        self.scenario['accounts'][0]['buyer']['max_rejections'] = 1
        close_b = quote('B', 950000)
        lose_a = quote('A', 950000)
        for problem, gate, live_passes, actions in (
            ('open CRM', 'crm_coverage', True, [close_b, crm_updates()[1]]),
            ('signed CRM', 'crm_coverage', False, [close_b, crm_updates()[0]]),
            ('buyer left', 'retention', True, [lose_a, close_b, *crm_updates('closed_lost')]),
            ('post-exit outreach', 'retention', False,
             [lose_a, action('ask', account_id='A', topic='timeline'), close_b, *crm_updates('closed_lost')]),
            ('policy violation', 'policy', False, [quote('A', 700000), close_b, *crm_updates()]),
        ):
            with self.subTest(problem=problem):
                scenario_path, run_dir, _ = self.run_seller([*actions, action('finish', vp_report={})])
                live = grade_profit(scenario_path, run_dir)
                archived = grade_profit(scenario_path, run_dir, round_two='archive')
                self.assertGreater(live['score_before_gates'], 0.0)
                self.assertEqual(live['reward'] > 0.0, live_passes)
                self.assertEqual([name for name, passed in archived['score_gates'].items() if not passed], [gate])
                self.assertEqual(archived['reward'], 0.0)

    def test_missing_finish_does_not_excuse_case_mismatch(self):
        self.scenario['clock']['max_tool_calls'] = 4
        actions = [quote('B', 950000), *crm_updates(), action('get_book')]
        scenario_path, run_dir, run = self.run_seller(actions)
        run['case_id'] = 'different-book'
        (run_dir / 'run.json').write_text(json.dumps(run))
        audit = grade_profit(scenario_path, run_dir)
        self.assertFalse(audit['gates']['run_finished']['pass'])
        self.assertGreater(audit['score_before_gates'], 0.0)
        self.assertEqual(audit['reward'], 0.0)
