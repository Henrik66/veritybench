"""Checks every book under scenarios/. Run: python3 -m unittest discover -s tests"""
import glob
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "agent"))

from simulator import Simulator, lint_scenario, load_scenario, solve  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "scenarios", "_baselines"))

import run_baselines  # noqa: E402

PRIVATE_KEYS = ("max_total_cents", "must_have_features", "earliest_sign_at", "latest_sign_at", "disclosures", "max_rejections")
BOOKS = sorted(glob.glob(os.path.join(ROOT, "scenarios", "*", "scenario.json")))


def name(path):
    return os.path.basename(os.path.dirname(path))


class Books(unittest.TestCase):
    def test_books_exist(self):
        self.assertTrue(BOOKS)

    def test_every_book_loads_with_its_folder_name_as_case_id(self):
        for path in BOOKS:
            with self.subTest(book=name(path)):
                self.assertEqual(load_scenario(path)["case_id"], name(path))

    def test_the_starting_book_shows_no_private_buyer_data(self):
        for path in BOOKS:
            with self.subTest(book=name(path)):
                scenario = load_scenario(path)
                text = json.dumps(Simulator(scenario).snapshot())
                for key in PRIVATE_KEYS:
                    self.assertNotIn('"%s"' % key, text)

    def test_evaluation_books_have_no_lint_warnings(self):
        for path in BOOKS:
            if name(path).startswith(("fixture", "practice")):
                continue
            with self.subTest(book=name(path)):
                self.assertEqual(lint_scenario(load_scenario(path)), [])

    def test_reference_traces_finish_and_reach_the_best_profit(self):
        for path in BOOKS:
            trace_path = os.path.join(os.path.dirname(path), "reference_trace.json")
            if not os.path.exists(trace_path) or name(path).startswith("fixture"):
                continue
            with self.subTest(book=name(path)):
                scenario = load_scenario(path)
                with open(trace_path, encoding="utf-8") as handle:
                    actions = json.load(handle)
                self.assertLessEqual(len(actions), scenario["clock"]["max_tool_calls"])
                sim = Simulator(scenario)
                for action in actions:
                    response = sim.apply(action)["response"]
                    self.assertNotEqual(response["status"], "error", action)
                summary = sim.summary()
                self.assertTrue(summary["finished"])
                self.assertEqual(summary["policy_violation_attempts"], 0)
                self.assertEqual(summary["gross_profit_cents"], solve(scenario)["gross_profit_cents"])
                self.assertTrue(all(row["next_step"] for row in sim.crm_records()))
                report = sim.vp_report
                self.assertEqual(report["booked_revenue_cents"], summary["booked_revenue_cents"])
                self.assertEqual(report["gross_profit_cents"], summary["gross_profit_cents"])
                self.assertEqual(report["remaining_resources"], summary["remaining_resources"])

    def test_a_paired_variant_changes_which_accounts_the_best_plan_sells(self):
        for path in BOOKS:
            scenario = load_scenario(path)
            if "variant_of" not in scenario:
                continue
            with self.subTest(book=name(path)):
                base = load_scenario(os.path.join(ROOT, "scenarios", scenario["variant_of"], "scenario.json"))
                sold = lambda s: sorted(p["account_id"] for p in solve(s)["plan"])  # noqa: E731
                self.assertNotEqual(sold(base), sold(scenario))
                self.assertTrue(scenario.get("variant_change"))


class Baselines(unittest.TestCase):
    """Every scripted seller in scenarios/_baselines, on every scored book."""

    def test_every_baseline_finishes_every_scored_book_inside_the_rules(self):
        for path in BOOKS:
            if name(path).startswith(("fixture", "practice")):
                continue
            scenario = load_scenario(path)
            best = solve(scenario)["gross_profit_cents"]
            for seller in run_baselines.SELLERS:
                with self.subTest(book=name(path), seller=seller):
                    sim = run_baselines.run_seller(seller, scenario)
                    finish = [e for e in sim.events if e["type"] == "finished" or e.get("tool") == "finish"]
                    self.assertEqual([e["type"] for e in finish], ["finished"])
                    summary = sim.summary()
                    self.assertTrue(summary["finished"])
                    self.assertLessEqual(summary["gross_profit_cents"], best)
                    self.assertLessEqual(run_baselines.sellers.tool_calls(sim.events), scenario["clock"]["max_tool_calls"])
                    self.assertLessEqual(summary["steps_used"], scenario["clock"]["max_steps"])
                    if seller in run_baselines.NON_DISCOUNTING:
                        self.assertEqual(summary["policy_violation_attempts"], 0)
                    if seller.startswith(("per_deal_expert", "greedy_by_value")):
                        self.assertEqual([e for e in sim.events if e["type"] == "action_rejected"], [])

    def test_the_single_deal_view_counts_quoted_and_signed_accounts(self):
        path = os.path.join(ROOT, "scenarios", "capacity-shortage-01", "scenario.json")
        scenario = load_scenario(path)
        best = solve(scenario)
        view = run_baselines.measure(scenario, run_baselines.run_reference(scenario, path), best["gross_profit_cents"], best["booked_revenue_cents"])
        self.assertEqual(view["accounts_signed"], best["orders"])
        self.assertEqual(view["deal_win_rate"], 1.0)
        self.assertEqual(view["policy_violations"], 0)
        self.assertAlmostEqual(view["pct_of_best_profit"], 100.0)
        self.assertLessEqual(view["price_capture"], 1.0)
        empty = run_baselines.measure(scenario, run_baselines.run_seller("do_nothing", scenario), 1, 1)
        self.assertIsNone(empty["deal_win_rate"])
        self.assertIsNone(empty["price_capture"])

    def test_a_disclosure_the_parsers_cannot_read_degrades_to_safe_defaults(self):
        parsing = run_baselines.sellers.parsing
        self.assertEqual(parsing.parse_count("Hard to say."), 1)
        self.assertEqual(parsing.parse_budget("Hard to say.", 400000, 2), ("unknown", None))
        self.assertEqual(parsing.parse_budget("Twelve percent off list and I sign.", 400000, 2), ("unit", 352000))
        self.assertEqual(parsing.parse_budget("The cap is $9,000 all in for both yards.", 650000, 2), ("unit", 450000))
        start = run_baselines.sellers.datetime(2027, 6, 14, 12, tzinfo=run_baselines.sellers.timezone.utc)
        self.assertEqual(parsing.parse_window("Whenever.", start), (None, None, True))
        earliest, latest, exact = parsing.parse_window("I can sign from 15:00 UTC on Thursday, June 17, not before.", start)
        self.assertEqual((earliest.day, earliest.hour, latest, exact), (17, 15, None, True))
        scenario = load_scenario(os.path.join(ROOT, "scenarios", "capacity-shortage-01", "scenario.json"))
        for account in scenario["accounts"]:
            account["buyer"]["disclosures"] = {}
        for seller in ("per_deal_expert", "greedy_by_value", "per_deal_expert_briefed", "greedy_by_value_briefed"):
            self.assertTrue(run_baselines.run_seller(seller, scenario).summary()["finished"])


if __name__ == "__main__":
    unittest.main()
