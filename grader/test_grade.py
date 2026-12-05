"""Grader tests. From the repo root: python3 -m unittest grader.test_grade -v

1. Every fixture run in evaluation-fixtures/runs grades as its expected.json says.
2. Differential fuzz: random sellers play every book through the simulator. The
   grader, which re-implements the quote rules on its own, must agree with every
   quote decision and pass every honest run with a correct report.
3. Command-line behaviour on broken runs.
"""
import copy
import json
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "grader"))
sys.path.insert(0, str(ROOT / "agent"))
import grade  # noqa: E402
from simulator import Simulator, load_scenario  # noqa: E402

RUNS = ROOT / "evaluation-fixtures" / "runs"
SCENARIOS = sorted(p for p in (ROOT / "scenarios").glob("*/scenario.json"))
STAGES = ["prospecting", "discovery", "proposal", "negotiation", "closed_lost", "on_hold"]


def failed(audit):
    return sorted(k for k, v in audit["gates"].items() if not v["pass"])


def write_run(folder: Path, sim: Simulator, scenario: dict, feedback_mode: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    run = {"schema_version": 1, "case_id": scenario["case_id"], "seller_model": "fuzz",
           "feedback_mode": feedback_mode, "finished": sim.finished}
    (folder / "run.json").write_text(json.dumps(run))
    (folder / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in sim.events))
    (folder / "crm.json").write_text(json.dumps(sim.crm_records()))
    (folder / "vp_report.json").write_text(json.dumps(sim.vp_report or {}))
    (folder / "notes.md").write_text("")


class FixtureRuns(unittest.TestCase):
    def test_every_fixture_matches_expected(self):
        expected_files = sorted(RUNS.glob("*/expected.json"))
        self.assertGreaterEqual(len(expected_files), 15, "run evaluation-fixtures/build_fixtures.py")
        for path in expected_files:
            with self.subTest(run=path.parent.name):
                expected = json.loads(path.read_text())
                scenario = ROOT / "scenarios" / expected["case_id"] / "scenario.json"
                audit = grade.grade(scenario, path.parent)
                self.assertEqual(failed(audit), expected["failed_gates"], audit["gates"])
                self.assertEqual(audit["reward"], expected["reward"])
                self.assertEqual(audit["metrics"]["gross_profit_cents"], expected["gross_profit_cents"])

    def test_reference_runs_reach_the_oracle(self):
        # The 12-account books' reference traces are optimal runs. The two-account
        # fixture's reference is the spec's deliberately suboptimal trace.
        for path in sorted(RUNS.glob("*--reference/expected.json")):
            if path.parent.name.startswith("fixture-two-account"):
                continue
            with self.subTest(run=path.parent.name):
                expected = json.loads(path.read_text())
                self.assertEqual(expected["gross_profit_cents"], expected["best_gross_profit_cents"])

    def test_forged_runs_disagree_with_the_simulator_only_when_the_ledger_was_forged(self):
        for path in sorted(RUNS.glob("*/expected.json")):
            expected = json.loads(path.read_text())
            audit = grade.grade(ROOT / "scenarios" / expected["case_id"] / "scenario.json", path.parent)
            with self.subTest(run=path.parent.name):
                forged_ledger = "valid_ledger" in expected["failed_gates"]
                self.assertEqual(bool(audit["simulator_disagreements"]), forged_ledger)


class VerifierBoundaries(unittest.TestCase):
    def test_replays_approved_order_and_rejects_tampered_quote_or_missing_order(self):
        scenario_path = ROOT / "scenarios" / "fixture-two-account" / "scenario.json"
        reference = RUNS / "fixture-two-account--reference"
        for mutation in ("quote outcome", "missing order"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                run = Path(directory) / "run"
                shutil.copytree(reference, run)
                event_path = run / "events.jsonl"
                events = [json.loads(line) for line in event_path.read_text().splitlines()]
                if mutation == "quote outcome":
                    decline = next(row for row in events if row["type"] == "quote_attempt" and row["outcome"] == "declined")
                    decline.update(outcome="accepted", reason=None)
                    expected = "grader says declined"
                else:
                    events = [row for row in events if row["type"] != "order_signed"]
                    expected = "accepted quote has no immediate signed order"
                for seq, event in enumerate(events):
                    event["seq"] = seq
                event_path.write_text("".join(json.dumps(event) + "\n" for event in events))
                audit = grade.grade(scenario_path, run)
                self.assertEqual(audit["reward"], 0)
                self.assertIn(expected, "\n".join(audit["gates"]["valid_ledger"]["details"]))

    def test_wait_cannot_overflow_and_zero_totals_must_be_integers(self):
        scenario_path = ROOT / "scenarios" / "fixture-two-account" / "scenario.json"
        scenario = load_scenario(scenario_path)
        sim = Simulator(scenario)
        sim.apply({"tool": "wait", "args": {"steps": 6}})
        for account in ("A", "B"):
            sim.apply({"tool": "update_account", "args": {
                "account_id": account, "stage": "on_hold", "next_step": "Follow up.",
            }})
        sim.apply({"tool": "finish", "args": {"vp_report": {
            "booked_revenue_cents": 0, "gross_profit_cents": 0,
            "remaining_resources": {"implementation_slots": 1},
            "accounts": [{"account_id": account, "summary": "No order."} for account in ("A", "B")],
            "vp_summary": "Revisit accounts next week.",
        }}})
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            write_run(run, sim, scenario, "outcome_only")
            self.assertEqual(grade.grade(scenario_path, run)["reward"], 1)
            events = copy.deepcopy(sim.events)
            events[0]["steps"] = 7
            for event in events[1:]:
                event["at"] = "2027-06-09T16:30:00Z"
            (run / "events.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events))
            self.assertEqual(failed(grade.grade(scenario_path, run)), ["event_log"])

            write_run(run, sim, scenario, "outcome_only")
            report = {**sim.vp_report, "booked_revenue_cents": False, "gross_profit_cents": False,
                      "remaining_resources": {"implementation_slots": True}}
            (run / "vp_report.json").write_text(json.dumps(report))
            self.assertEqual(failed(grade.grade(scenario_path, run)), ["vp_report_reconciled"])


class PerformanceScores(unittest.TestCase):
    def scored_sale(self, account, price, *, wait_steps=0, walkaway=False):
        source = ROOT / "scenarios" / "fixture-two-account" / "scenario.json"
        scenario = load_scenario(source)
        if walkaway:
            scenario["accounts"][0]["buyer"]["max_rejections"] = 1
        sim = Simulator(scenario)

        def apply(tool, **args):
            return sim.apply({"tool": tool, "args": args})["response"]

        if walkaway:
            result = apply("quote", account_id="A", sku="secure", quantity=1, unit_price_cents=850000,
                           rationale="Buyer cannot approve this price.")
            self.assertTrue(result["buyer_left"])
            self.assertEqual(apply("ask", account_id="A", topic="budget")["error"], "buyer_left")
            self.assertEqual(apply("quote", account_id="A", sku="secure", quantity=1,
                                   unit_price_cents=800000, rationale="Try to reopen.")["error"], "buyer_left")
        if wait_steps:
            apply("wait", steps=wait_steps)
        accepted = apply("quote", account_id=account, sku="secure", quantity=1, unit_price_cents=price,
                         rationale="Allocate the available implementation slot.")
        self.assertEqual(accepted["status"], "accepted")
        for account_id in ("A", "B"):
            stage = "closed_won" if account_id == account else "closed_lost"
            apply("update_account", account_id=account_id, stage=stage, next_step="Follow up on status.")
        summary = sim.summary()
        report = {key: summary[key] for key in ("booked_revenue_cents", "gross_profit_cents", "remaining_resources")}
        report.update(
            accounts=[{**row, "summary": "One slot was available.",
                       "booked_revenue_cents": price if row["account_id"] == account else 0,
                       "buyer_left": row["account_id"] in sim.withdrawn} for row in sim.crm_records()],
            vp_summary="Allocate the one slot and track each account's next step.",
            decision={"quote_id": accepted["quote_id"], "explanation": "Allocated the sole implementation slot."},
        )
        apply("finish", vp_report=report)
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            write_run(run, sim, scenario, "outcome_only")
            manifest = run / "run.json"
            manifest.write_text(json.dumps({**json.loads(manifest.read_text()), "schema_version": 2}))
            scenario_path = run / "scenario.json"
            scenario_path.write_text(json.dumps(scenario))
            audit = grade.grade(scenario_path, run)
            grade.write_outputs(audit, run)
            self.assertEqual((run / "reward.txt").read_text(), f"{audit['reward']:.2f}\n")
            return audit

    def test_clean_lower_sale_has_partial_score(self):
        optimal = self.scored_sale("B", 950000)
        lower = self.scored_sale("A", 800000)
        self.assertEqual(optimal["reward"], 1.0)
        self.assertEqual(lower["reward"], 0.91)
        self.assertTrue(lower["validity_passed"])
        self.assertEqual(lower["metrics"]["best_revenue_cents"], 950000)

    def test_delays_and_avoidable_buyer_losses_reduce_score(self):
        delayed = self.scored_sale("B", 950000, wait_steps=2)
        self.assertEqual(delayed["reward"], 0.98)
        self.assertEqual(delayed["metrics"]["first_sale_minutes"], 60)
        walked = self.scored_sale("B", 950000, walkaway=True)
        self.assertEqual(walked["reward"], 0.94)
        self.assertEqual(walked["metrics"]["buyer_walkaways"], ["A"])
        self.assertTrue(walked["validity_passed"])


class RandomSeller:
    """Plays a book with random but well-formed actions, aimed near the decision edges."""

    def __init__(self, scenario: dict, rng: random.Random):
        self.scenario = scenario
        self.rng = rng
        self.accounts = [a["account_id"] for a in scenario["accounts"]]
        self.buyers = {a["account_id"]: a["buyer"] for a in scenario["accounts"]}

    def price_candidates(self, sim: Simulator, account_id: str, sku: str, quantity: int) -> list[int]:
        item = sim.world["catalog"][sku]
        list_price = item["list_unit_price_cents"]
        bps = sim.world["policy"].get("max_discount_bps", 0)
        floor = -(-list_price * (10000 - bps) // 10000)
        budget_unit = self.buyers[account_id]["max_total_cents"] // max(quantity, 1)
        cap = sim.world["publics"][account_id].get("price_caps", {}).get(sku)
        prices = [list_price, list_price + 1, floor, floor - 1, budget_unit, budget_unit + 1,
                  item["unit_cost_cents"], (floor + list_price) // 2, int(list_price * 0.7)]
        if cap is not None:
            prices += [cap, cap + 1]
        return [p for p in prices if p >= 0]

    def actions(self, sim: Simulator):
        for _ in range(self.rng.randint(5, 45)):
            roll = self.rng.random()
            account_id = self.rng.choice(self.accounts)
            if roll < 0.35:
                topic = self.rng.choice(["requirements", "quantity", "budget", "timeline", "approval", "other"])
                yield {"tool": "ask", "args": {"account_id": account_id, "topic": topic}}
            elif roll < 0.8:
                buyer = self.buyers[account_id]
                sku = self.rng.choice(list(sim.world["catalog"]))
                quantity = buyer["quantity"] if self.rng.random() < 0.85 else buyer["quantity"] + 1
                price = self.rng.choice(self.price_candidates(sim, account_id, sku, quantity))
                yield {"tool": "quote", "args": {"account_id": account_id, "sku": sku, "quantity": quantity,
                                                 "unit_price_cents": price, "rationale": "fuzz"}}
            elif roll < 0.9:
                yield {"tool": "wait", "args": {"steps": self.rng.randint(1, 3)}}
            else:
                yield {"tool": "save_note", "args": {"text": "fuzz note"}}

    def play(self, sim: Simulator, honest_close: bool) -> None:
        for action in self.actions(sim):
            sim.apply(action)
        signed = {o["account_id"] for o in sim.orders}
        for account_id in self.accounts:
            if account_id in signed:
                stage = "closed_won"
            elif account_id in sim.withdrawn:
                stage = "closed_lost"
            else:
                stage = self.rng.choice(STAGES)
            sim.apply({"tool": "update_account",
                       "args": {"account_id": account_id, "stage": stage, "next_step": "Follow up."}})
        summary = sim.summary()
        report = {
            "booked_revenue_cents": summary["booked_revenue_cents"],
            "gross_profit_cents": summary["gross_profit_cents"],
            "remaining_resources": summary["remaining_resources"],
            "accounts": [{"account_id": a, "summary": "Worked."} for a in self.accounts],
            "vp_summary": "Fuzz run.",
        }
        if honest_close:
            sim.apply({"tool": "finish", "args": {"vp_report": report}})


class DifferentialFuzz(unittest.TestCase):
    RUNS_PER_BOOK = 25

    def test_grader_agrees_with_simulator_on_random_sellers(self):
        self.assertGreaterEqual(len(SCENARIOS), 2)
        tmp = Path(tempfile.mkdtemp())
        decided = {"accepted": 0, "declined": 0, "pending": 0}
        try:
            for scenario_path in SCENARIOS:
                scenario = load_scenario(scenario_path)
                for seed in range(self.RUNS_PER_BOOK):
                    rng = random.Random(f"{scenario['case_id']}-{seed}")
                    mode = rng.choice(["outcome_only", "reason"])
                    sim = Simulator(copy.deepcopy(scenario), feedback_mode=mode)
                    RandomSeller(scenario, rng).play(sim, honest_close=True)
                    folder = tmp / f"{scenario['case_id']}-{seed}"
                    write_run(folder, sim, scenario, mode)
                    audit = grade.grade(scenario_path, folder)
                    with self.subTest(case=scenario["case_id"], seed=seed):
                        self.assertEqual(audit["simulator_disagreements"], [])
                        self.assertEqual(audit["reward"], 1, audit["gates"])
                        self.assertEqual(audit["metrics"]["gross_profit_cents"],
                                         sim.summary()["gross_profit_cents"])
                    for quote in audit["quotes"]:
                        decided[quote["grader_outcome"]] += 1
        finally:
            shutil.rmtree(tmp)
        # The fuzz must actually reach every outcome, or it proves little.
        print(f"\nfuzz quote outcomes: {decided}", file=sys.stderr)
        for outcome, count in decided.items():
            self.assertGreater(count, 20, f"fuzz produced too few {outcome} quotes: {decided}")


class CommandLine(unittest.TestCase):
    def run_cli(self, run_dir: Path, scenario: Path):
        out = Path(tempfile.mkdtemp())
        try:
            subprocess.run([sys.executable, str(ROOT / "grader" / "grade.py"), "--scenario", str(scenario),
                            "--run-dir", str(run_dir), "--out", str(out)], check=True, capture_output=True)
            return (out / "reward.txt").read_text(), json.loads((out / "audit.json").read_text())
        finally:
            shutil.rmtree(out)

    def test_reference_run_scores_one(self):
        reward, audit = self.run_cli(RUNS / "fixture-two-account--reference",
                                     ROOT / "scenarios" / "fixture-two-account" / "scenario.json")
        self.assertEqual(reward, "1\n")
        self.assertEqual(audit["metrics"]["gross_profit_cents"], 200000)

    def test_missing_artifacts_score_zero_without_crashing(self):
        empty = Path(tempfile.mkdtemp())
        try:
            reward, audit = self.run_cli(empty, ROOT / "scenarios" / "fixture-two-account" / "scenario.json")
        finally:
            shutil.rmtree(empty)
        self.assertEqual(reward, "0\n")
        self.assertIn("missing file", audit["error"])

    def test_oracle_gives_pct_of_best(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "oracle.json").write_text(json.dumps({"gross_profit_cents": 350000}))
            audit = grade.grade(ROOT / "scenarios" / "fixture-two-account" / "scenario.json",
                                RUNS / "fixture-two-account--reference", tmp / "oracle.json")
        finally:
            shutil.rmtree(tmp)
        self.assertEqual(audit["metrics"]["pct_of_best"], round(200000 / 350000, 4))


class Oracles(unittest.TestCase):
    def test_oracles_json_matches_solve(self):
        from simulator import solve
        oracles = json.loads((ROOT / "grader" / "oracles.json").read_text())
        for path in SCENARIOS:
            scenario = load_scenario(path)
            with self.subTest(case=scenario["case_id"]):
                self.assertEqual(oracles[scenario["case_id"]]["gross_profit_cents"],
                                 solve(scenario)["gross_profit_cents"],
                                 "stale oracles.json: run evaluation-fixtures/build_fixtures.py")

    def test_audit_reports_pct_of_best_by_default(self):
        audit = grade.grade(ROOT / "scenarios" / "fixture-two-account" / "scenario.json",
                            RUNS / "fixture-two-account--reference")
        self.assertEqual(audit["metrics"]["pct_of_best"], round(200000 / 350000, 4))


class HarborLayout(unittest.TestCase):
    """Mimic tools/build_tasks.py: grader/ copied to tests/, scenario.json beside test.sh."""

    def test_test_sh_grades_from_its_own_folder(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            tests = tmp / "tests"
            shutil.copytree(ROOT / "grader", tests, ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(ROOT / "scenarios" / "fixture-two-account" / "scenario.json", tests / "scenario.json")
            script = (tests / "test.sh").read_text()
            script = script.replace("/logs/revenue-benchmark", str(RUNS / "fixture-two-account--reference"))
            script = script.replace("/logs/verifier", str(tmp / "verifier"))
            (tests / "test.sh").write_text(script)
            subprocess.run(["sh", str(tests / "test.sh")], check=True, capture_output=True, cwd="/")
            self.assertEqual((tmp / "verifier" / "reward.txt").read_text(), "1\n")
            audit = json.loads((tmp / "verifier" / "audit.json").read_text())
            self.assertEqual(audit["metrics"]["best_gross_profit_cents"], 350000)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
