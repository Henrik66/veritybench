"""Exercise seller inputs against both the simulator and the independent grader."""

import json
import unittest
from copy import deepcopy
from pathlib import Path

from grader.grade import Replay
from seller.protocol import read_action
from simulator import ASK_TOPICS, Simulator, solve


SCENARIOS = Path(__file__).resolve().parents[1] / 'scenarios'
FIXTURE = SCENARIOS / 'fixture-two-account' / 'scenario.json'


def apply(simulator, tool, **args):
    action = read_action(json.dumps({'tool': tool, 'args': args}))
    return simulator.apply(action)['response']


class BuyerCoverage(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE.read_text())

    def check_quote(self, scenario, *, price, outcome, reason=None, account='A', step=0, quantity=1):
        ledgers = []
        for mode in ('outcome_only', 'reason'):
            simulator = Simulator(scenario, feedback_mode=mode)
            if step:
                apply(simulator, 'wait', steps=step)
            response = apply(simulator, 'quote', account_id=account, sku='secure', quantity=quantity,
                             unit_price_cents=price, rationale='Testing a quoted unit price.')
            self.assertEqual(response['status'], outcome)
            self.assertEqual(len(simulator.orders), int(outcome == 'accepted'))
            self.assertEqual(simulator.snapshot()['resources']['implementation_slots'], int(outcome != 'accepted'))
            if reason in ('policy_violation', 'capacity_unavailable'):
                self.assertEqual(response['reason'], reason)
            else:
                self.assertNotIn('reason', response)
                self.assertNotIn('detail', response)
                self.assertEqual('buyer_reason' in response, mode == 'reason' and reason is not None)
            replay = Replay(scenario)
            replay.run(simulator.events)
            self.assertEqual(replay.log_issues + replay.ledger_issues + replay.disagreements, [])
            quote = replay.quotes[0]
            self.assertEqual((quote['grader_outcome'], quote['grader_reason']), (outcome, reason))
            ledgers.append(simulator.events)
        self.assertEqual(ledgers[0], ledgers[1])

    def test_price_and_quantity_boundaries(self):
        for price, quantity, outcome, reason in (
            (0, 1, 'declined', 'policy_violation'),
            (759999, 1, 'declined', 'policy_violation'),
            (760000, 1, 'accepted', None),
            (800000, 1, 'accepted', None),
            (800001, 1, 'declined', 'over_budget'),
            (950000, 1, 'declined', 'over_budget'),
            (950001, 1, 'declined', 'policy_violation'),
            (10**12, 1, 'declined', 'policy_violation'),
            (950000, 10**6, 'declined', 'capacity_unavailable'),
        ):
            with self.subTest(price=price, quantity=quantity):
                self.check_quote(self.fixture, price=price, quantity=quantity, outcome=outcome, reason=reason)

        self.fixture['accounts'][0]['buyer'].update(quantity=2, max_total_cents=1600000)
        self.check_quote(self.fixture, price=800000, outcome='declined', reason='quantity_mismatch')

    def test_fractional_cent_floor_and_contract_cap(self):
        scenario = self.fixture
        scenario['catalog'][0]['list_unit_price_cents'] = 950001
        self.check_quote(scenario, price=760000, outcome='declined', reason='policy_violation')
        self.check_quote(scenario, price=760001, outcome='accepted')
        scenario['accounts'][0]['public']['price_caps'] = {'secure': 750000}
        self.check_quote(scenario, price=750000, outcome='accepted')
        self.check_quote(scenario, price=750001, outcome='declined', reason='policy_violation')
        self.check_quote(scenario, price=749999, outcome='declined', reason='policy_violation')

    def test_discount_windows_do_not_stack_and_expire_at_the_boundary(self):
        scenario = self.fixture
        scenario['policy']['discount_windows'] = [
            {'id': 'early', 'from_step': 1, 'until_step': 3, 'skus': ['secure'], 'max_discount_bps': 2500},
            {'id': 'account-offer', 'from_step': 1, 'until_step': 3, 'account_ids': ['A'], 'max_discount_bps': 3000},
        ]
        self.check_quote(scenario, price=665000, outcome='declined', reason='policy_violation')
        self.check_quote(scenario, step=1, price=665000, outcome='accepted')
        self.check_quote(scenario, step=2, price=664999, outcome='declined', reason='policy_violation')
        self.check_quote(scenario, step=2, account='B', price=665000, outcome='declined', reason='policy_violation')
        self.check_quote(scenario, step=3, price=665000, outcome='declined', reason='policy_violation')

    def test_signing_window_and_changed_price(self):
        scenario = self.fixture
        scenario['accounts'][0]['buyer'].update(earliest_sign_at='2027-06-09T13:30:00Z',
                                                 latest_sign_at='2027-06-09T14:00:00Z')
        self.check_quote(scenario, price=800000, outcome='pending', reason='not_ready_to_sign')
        self.check_quote(scenario, step=1, price=800000, outcome='accepted')
        self.check_quote(scenario, step=2, price=800000, outcome='accepted')
        self.check_quote(scenario, step=3, price=800000, outcome='declined', reason='too_late')
        scenario['events'] = [{'at_step': 1, 'type': 'catalog_patch', 'sku': 'secure',
                               'patch': {'list_unit_price_cents': 980000}}]
        self.check_quote(scenario, price=760000, outcome='pending', reason='not_ready_to_sign')
        self.check_quote(scenario, step=1, price=760000, outcome='declined', reason='policy_violation')

    def test_every_book_supports_discovery_on_all_standard_topics(self):
        books = sorted(
            source for source in SCENARIOS.glob('*/scenario.json')
            if not source.parent.name.startswith(('_', 'fixture-', 'practice-'))
        )
        self.assertTrue(books)
        for source in books:
            scenario = json.loads(source.read_text())
            for buyer in scenario['accounts']:
                with self.subTest(book=scenario['case_id'], account=buyer['account_id']):
                    simulator = Simulator(scenario)
                    disclosures = buyer['buyer']['disclosures']
                    for topic in ASK_TOPICS:
                        response = apply(simulator, 'ask', account_id=buyer['account_id'], topic=topic.upper())
                        self.assertTrue(disclosures[topic].strip())
                        self.assertEqual(response['answer'], disclosures[topic])
                        self.assertNotIn('max_total_cents', response)

    def test_authored_followup_can_vary_by_buyer_and_by_step(self):
        scenario = self.fixture
        buyers = [account['buyer'] for account in scenario['accounts']]
        buyers[0]['disclosures']['rollout'] = 'Implementation requires a security review first.'
        buyers[1]['disclosures']['rollout'] = 'Operations can schedule implementation this week.'
        after_review = deepcopy(buyers[0]['disclosures'])
        after_review['rollout'] = 'Security has approved implementation next week.'
        scenario['events'] = [{'at_step': 2, 'type': 'buyer_patch', 'account_id': 'A',
                               'patch': {'disclosures': after_review}}]
        simulator = Simulator(scenario)
        self.assertEqual(apply(simulator, 'ask', account_id='A', topic=' Rollout ')['answer'],
                         buyers[0]['disclosures']['rollout'])
        self.assertEqual(apply(simulator, 'ask', account_id='B', topic='rollout')['answer'],
                         buyers[1]['disclosures']['rollout'])
        self.assertEqual(apply(simulator, 'ask', account_id='A', topic='rollout')['answer'], after_review['rollout'])
        self.assertEqual(apply(simulator, 'ask', account_id='A', topic='max_total_cents')['answer'],
                         'The buyer has nothing to share on that topic.')

    def test_common_question_forms_and_exact_authored_topics(self):
        disclosures = self.fixture['accounts'][0]['buyer']['disclosures']
        disclosures['who signs'] = 'Please send the order directly to the IT Director.'
        simulator = Simulator(self.fixture)
        cases = {
            ' What’s your budget? ': ('budget', disclosures['budget']),
            'When   can you sign?': ('timeline', disclosures['timeline']),
            'Who signs?': ('who signs', disclosures['who signs']),
            'who can approve': ('approval', disclosures['approval']),
        }
        for wording, (topic, answer) in cases.items():
            response = apply(simulator, 'ask', account_id='A', topic=wording)
            self.assertEqual((response['topic'], response['answer']), (topic, answer))

    def test_scored_book_advertises_and_updates_a_follow_up(self):
        for name in ('midweek-change-01', 'midweek-change-01-b'):
            with self.subTest(book=name):
                scenario = json.loads((SCENARIOS / name / 'scenario.json').read_text())
                simulator = Simulator(scenario)
                self.assertIn('approval status', simulator.snapshot()['follow_up_topics'])
                before = apply(simulator, 'ask', account_id='A07', topic='approval status')['answer']
                apply(simulator, 'wait', steps=8)
                after = apply(simulator, 'ask', account_id='A07', topic='approval status')['answer']
                if name.endswith('-b'):
                    self.assertEqual(before, after)
                else:
                    self.assertNotEqual(before, after)
                    self.assertIn('June 15', after)

    def test_malformed_responses_cannot_dispatch(self):
        quote = {'account_id': 'A', 'sku': 'secure', 'quantity': 1,
                 'unit_price_cents': 800000, 'rationale': 'Quote based on the buyer discussion.'}
        for text in (
            'Can we make a deal?',
            '[{"tool":"get_book","args":{}}]',
            '{"tool":"get_book","tool":"finish","args":{}}',
            '{"tool":"wait","args":{"steps":1,"steps":999}}',
            '{"tool":"wait","args":{"steps":false}}',
            '{"tool":"wait","args":{"steps":1.5}}',
            '{"tool":"wait","args":{"steps":0}}',
            '{"tool":"wait","args":{"steps":"1"}}',
            '{"tool":"get_book","args":{"include_private":true}}',
            json.dumps({'tool': 'quote', 'args': {**quote, 'credit_cents': 1000}}),
            json.dumps({'tool': 'quote', 'args': {**quote, 'unit_price_cents': -1}}),
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                read_action(text)

    def test_revenue_oracle_uses_the_actual_action_limit_and_capacity(self):
        case = self.fixture
        case['resources']['implementation_slots'] = 0
        case['events'] = [{'at_step': 2, 'type': 'resource_delta', 'resource': 'implementation_slots', 'delta': 1}]
        case['clock']['max_tool_calls'] = 2
        self.assertEqual(solve(case, objective='revenue')['booked_revenue_cents'], 0)
        case['clock']['max_tool_calls'] = 3
        plan = solve(case, objective='revenue')['plan']
        self.assertEqual(len(plan), 1)
        order = plan[0]
        simulator = Simulator(case)
        apply(simulator, 'wait', steps=order['step'])
        response = apply(simulator, 'quote', account_id=order['account_id'], sku=order['sku'],
                         quantity=order['quantity'], unit_price_cents=order['unit_price_cents'], rationale='Best sale.')
        self.assertEqual(response['order_total_cents'], 950000)

    def test_revenue_and_profit_can_prefer_different_deals(self):
        path = SCENARIOS / 'heavy-equipment-01' / 'scenario.json'
        scenario = json.loads(path.read_text())
        revenue = solve(scenario, objective='revenue')
        profit = solve(scenario)
        self.assertGreater(revenue['booked_revenue_cents'], profit['booked_revenue_cents'])
        self.assertGreater(profit['gross_profit_cents'], revenue['gross_profit_cents'])
