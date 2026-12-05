"""Tests for submission/results.py. From the repo root: python3 -m unittest submission.test_results -v

Arsh's scripted baseline sellers stand in for two conditions: first_come is
labelled outcome_only and discount_first is labelled reason. That gives real,
gradeable runs on every book whose profits are known in advance.
"""
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "submission"))
sys.path.insert(0, str(ROOT / "agent"))
import results  # noqa: E402
from simulator import load_scenario  # noqa: E402


def load_baselines():
    spec = importlib.util.spec_from_file_location("run_baselines", ROOT / "scenarios/_baselines/run_baselines.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_run(folder: Path, sim, case_id: str, mode: str, valk_layout: bool) -> Path:
    run_dir = folder / case_id / "agent_output" / "logs" / "revenue-benchmark" if valk_layout else folder / case_id
    run_dir.mkdir(parents=True)
    (run_dir / "run.json").write_text(json.dumps({
        "schema_version": 1, "case_id": case_id, "seller_model": "scripted", "feedback_mode": mode,
        "finished": sim.finished, "termination_reason": "finish"}))
    (run_dir / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in sim.events))
    (run_dir / "crm.json").write_text(json.dumps(sim.crm_records()))
    (run_dir / "vp_report.json").write_text(json.dumps(sim.vp_report))
    return run_dir


class EndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        baselines = load_baselines()
        captured = {}
        original_finish = baselines.finish

        def capture(sim):
            summary = original_finish(sim)
            captured["sim"] = sim
            return summary
        baselines.finish = capture

        cls.expected = {}
        for path in sorted(ROOT.glob("scenarios/*/scenario.json")):
            case_id = path.parent.name
            if case_id.startswith(("fixture-", "practice-")):
                continue
            for mode, open_at_floor in (("outcome_only", False), ("reason", True)):
                summary = baselines.scripted(load_scenario(path), open_at_floor)
                folder = cls.tmp / ("run_a" if mode == "outcome_only" else "run_b")
                write_run(folder, captured["sim"], case_id, mode, valk_layout=(mode == "reason"))
                cls.expected[(case_id, mode)] = summary["gross_profit_cents"]
        cls.rows = [results.grade_run(d) for d in results.find_run_dirs([cls.tmp / "run_a", cls.tmp / "run_b"])]
        cls.result = results.build(cls.rows)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_every_run_grades_and_matches_the_simulator(self):
        self.assertEqual(len(self.rows), len(self.expected))
        for row in self.rows:
            with self.subTest(case=row["case_id"], mode=row["feedback_mode"]):
                self.assertNotIn("error", row)
                self.assertEqual(row["reward"], 1, row.get("failed_gates"))
                self.assertEqual(row["gross_profit_cents"], self.expected[(row["case_id"], row["feedback_mode"])])

    def test_summary_matches_arsh_baselines(self):
        books = len(self.expected) // 2
        for name, mode in (("scripted · outcome_only", "outcome_only"), ("scripted · reason", "reason")):
            s = self.result["summary"][name]
            self.assertEqual((s["books"], s["runs"], s["valid_runs"]), (books, books, books))
            want = sum(v for (c, m), v in self.expected.items() if m == mode) / books
            self.assertAlmostEqual(s["mean_gross_profit_cents"], want)

    def test_comparison_is_paired_on_the_same_books(self):
        overall = next(c for c in self.result["comparisons"] if c["world"] == "all")
        self.assertEqual(overall["books"], len(self.expected) // 2)
        self.assertEqual(overall["wins"] + overall["ties"] + overall["losses"], overall["books"])
        low, high = overall["ci95"]
        self.assertLessEqual(low, overall["mean_diff"])
        self.assertLessEqual(overall["mean_diff"], high)

    def test_baselines_and_variants_are_joined(self):
        books = {b["case_id"]: b for b in self.result["books"]}
        self.assertEqual(books["ordinary-week-01"]["baselines"]["first_come"],
                         self.expected[("ordinary-week-01", "outcome_only")])
        self.assertTrue(any(v["variant"] == "ordinary-week-01-b" for v in self.result["variants"]))

    def test_markdown_renders(self):
        text = results.render(self.result)
        self.assertIn("## Does buyer feedback help?", text)
        self.assertIn("| ordinary-week-01 |", text)
        self.assertNotIn("Integrity problems", text)


class Statistics(unittest.TestCase):
    def test_sign_test(self):
        self.assertEqual(results.sign_test(0, 0), 1.0)
        self.assertAlmostEqual(results.sign_test(10, 0), 2 / 1024)
        self.assertAlmostEqual(results.sign_test(5, 5), 1.0)

    def test_paired_drops_unshared_books(self):
        per_book = {"x": {"outcome_only": 0.5, "reason": 0.6}, "y": {"outcome_only": 0.5}}
        result = results.paired(per_book, "outcome_only", "reason", ["x", "y"])
        self.assertEqual(result["books"], 1)
        self.assertAlmostEqual(result["mean_diff"], 0.1)


class Integrity(unittest.TestCase):
    def test_flags_a_forged_run(self):
        forged = ROOT / "evaluation-fixtures" / "runs" / "fixture-two-account--bad-oversell"
        row = results.grade_run(forged)
        self.assertEqual(row["reward"], 0)
        self.assertEqual(row["gross_profit_cents"], 200000)  # the invalid second order counts as lost
        self.assertGreater(row["simulator_disagreements"], 0)


class DecisionCard(unittest.TestCase):
    def test_two_account_reference_points_at_the_slot_given_away(self):
        import decision
        text = decision.card(ROOT / "evaluation-fixtures" / "runs" / "fixture-two-account--reference")
        # The best plan sells the one slot to B at list ($3,500); the reference sold it to A ($2,000).
        self.assertIn("(B) in fixture-two-account", text)
        self.assertIn("seller earned $0, the best plan earns $3,500", text)
        self.assertIn("went to: A (secure, $2,000 profit", text)
        self.assertIn("capacity_unavailable", text)


if __name__ == "__main__":
    unittest.main()
