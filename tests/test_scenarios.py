"""Checks every book under scenarios/. Run: python3 -m unittest discover -s tests"""
import glob
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "agent"))

from simulator import Simulator, lint_scenario, load_scenario, solve  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
