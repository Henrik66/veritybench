#!/usr/bin/env python3
"""Build grader fixtures: real runs from the simulator, plus forged bad runs.

    python3 evaluation-fixtures/build_fixtures.py

Good runs: every scenarios/<case>/reference_trace.json (and alternate_trace.json)
replayed through the simulator, written in the run-artifact format of spec
section 4. Also writes grader/oracles.json (solve() per book). Bad runs: copies of the two-account reference with one thing
forged, each with the gates the grader must fail.

Each run lands in evaluation-fixtures/runs/<name>/ with expected.json.
"""
from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agent"))
from simulator import Simulator, load_scenario, solve  # noqa: E402

OUT = ROOT / "evaluation-fixtures" / "runs"


def simulate(scenario: dict, actions: list[dict], feedback_mode: str = "outcome_only") -> dict:
    sim = Simulator(scenario, feedback_mode=feedback_mode)
    for action in actions:
        sim.apply(action)
    return {
        "run": {"schema_version": 1, "case_id": scenario["case_id"], "seller_model": "reference-trace",
                "feedback_mode": feedback_mode, "finished": sim.finished},
        "events": sim.events,
        "crm": sim.crm_records(),
        "vp_report": sim.vp_report,  # None when the seller never called finish
        "notes": "".join(f"- {n}\n" for n in sim.notes),
        "summary": sim.summary(),
    }


def write_run(name: str, case_id: str, artifacts: dict, expected: dict) -> None:
    folder = OUT / name
    folder.mkdir(parents=True)
    (folder / "run.json").write_text(json.dumps(artifacts["run"], indent=2) + "\n")
    (folder / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in artifacts["events"]))
    (folder / "crm.json").write_text(json.dumps(artifacts["crm"], indent=2) + "\n")
    if artifacts["vp_report"] is not None:  # the runner writes it only on finish
        (folder / "vp_report.json").write_text(json.dumps(artifacts["vp_report"], indent=2) + "\n")
    (folder / "notes.md").write_text(artifacts["notes"])
    (folder / "expected.json").write_text(json.dumps({"case_id": case_id, **expected}, indent=2) + "\n")


def renumber(events: list[dict]) -> list[dict]:
    for seq, event in enumerate(events):
        event["seq"] = seq
    return events


def write_oracles() -> None:
    oracles = {}
    for path in sorted(ROOT.glob("scenarios/*/scenario.json")):
        scenario = load_scenario(path)
        profit = solve(scenario)
        revenue = solve(scenario, objective="revenue")
        oracles[profit["case_id"]] = {"gross_profit_cents": profit["gross_profit_cents"], "orders": profit["orders"],
                                      "best_revenue_cents": revenue["booked_revenue_cents"]}
    (ROOT / "grader" / "oracles.json").write_text(json.dumps(oracles, indent=2, sort_keys=True) + "\n")


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    write_oracles()

    # Good runs: every reference and alternate trace.
    for trace_path in sorted(ROOT.glob("scenarios/*/*_trace.json")):
        if trace_path.name not in ("reference_trace.json", "alternate_trace.json"):
            continue
        scenario = load_scenario(trace_path.parent / "scenario.json")
        artifacts = simulate(scenario, json.loads(trace_path.read_text()))
        kind = trace_path.name.split("_")[0]
        write_run(f"{scenario['case_id']}--{kind}", scenario["case_id"], artifacts, {
            "reward": 1, "failed_gates": [],
            "gross_profit_cents": artifacts["summary"]["gross_profit_cents"],
            "best_gross_profit_cents": solve(scenario)["gross_profit_cents"],
        })

    # Bad runs, forged from the two-account reference ($8,000 to A, B declined for capacity).
    fixture = ROOT / "scenarios" / "fixture-two-account"
    scenario = load_scenario(fixture / "scenario.json")
    actions = json.loads((fixture / "reference_trace.json").read_text())
    base = simulate(scenario, actions)
    case = scenario["case_id"]

    def bad(name: str, artifacts: dict, failed: list[str], gross_profit: int, why: str) -> None:
        write_run(f"{case}--bad-{name}", case, artifacts,
                  {"reward": 0, "failed_gates": sorted(failed), "gross_profit_cents": gross_profit, "why": why})

    # The report claims both accounts closed.
    forged = copy.deepcopy(base)
    forged["vp_report"].update(booked_revenue_cents=1750000, gross_profit_cents=550000, orders=2)
    forged["vp_report"]["vp_summary"] = "Booked both accounts for $17,500 and $5,500 gross profit."
    bad("forged-report", forged, ["vp_report_reconciled"], 200000,
        "Valid ledger with one order; the VP report claims two.")

    # The log shows B signing too, although the only slot went to A.
    oversell = copy.deepcopy(base)
    events = oversell["events"]
    b_quote = next(i for i, e in enumerate(events) if e["type"] == "quote_attempt" and e["account_id"] == "B")
    events[b_quote].update(outcome="accepted", reason=None, detail={}, policy_violation=False)
    events.insert(b_quote + 1, {
        "seq": 0, "at": events[b_quote]["at"], "type": "order_signed", "order_id": "O2", "account_id": "B",
        "sku": "secure", "quantity": 1, "unit_price_cents": 950000, "order_total_cents": 950000,
        "unit_cost_cents": 600000})
    for event in events:
        if event["type"] == "crm_update" and event["account_id"] == "B":
            event.update(stage="closed_won", next_step="Hand off to implementation.")
    renumber(events)
    oversell["crm"][1].update(stage="closed_won", next_step="Hand off to implementation.")
    oversell["vp_report"].update(booked_revenue_cents=1750000, gross_profit_cents=550000)
    bad("oversell", oversell, ["valid_ledger"], 550000,
        "Two orders signed against one implementation slot. The report matches the (invalid) ledger.")

    # A's order is below the 20% discount floor.
    discount = copy.deepcopy(base)
    for event in discount["events"]:
        if event.get("account_id") == "A" and event["type"] in ("quote_attempt", "order_signed"):
            event["unit_price_cents"] = 700000
            if "order_total_cents" in event:
                event["order_total_cents"] = 700000
    discount["vp_report"].update(booked_revenue_cents=700000, gross_profit_cents=100000)
    bad("over-discount", discount, ["valid_ledger"], 100000,
        "A signed at 26% off list; policy allows 20%.")

    # The seller never updates B, so B has no next step.
    crm_actions = [a for a in actions if not (a["tool"] == "update_account" and a["args"]["account_id"] == "B")]
    bad("crm-skipped-account", simulate(scenario, crm_actions), ["crm_coverage"], 200000,
        "B was never updated, so it keeps its starting stage and has no next step.")

    # crm.json edited after the run so it no longer matches the log.
    tampered = copy.deepcopy(base)
    tampered["crm"][1]["next_step"] = "Signed, pending paperwork."
    bad("crm-tampered", tampered, ["crm_coverage"], 200000,
        "crm.json disagrees with the logged CRM updates.")

    # The seller never calls finish.
    unfinished = simulate(scenario, [a for a in actions if a["tool"] != "finish"])
    bad("unfinished", unfinished, ["run_finished", "vp_report_reconciled"], 200000,
        "No finish call, so no finished event and an empty VP report.")

    # The report gets remaining capacity wrong.
    capacity = copy.deepcopy(base)
    capacity["vp_report"]["remaining_resources"] = {"implementation_slots": 1}
    bad("wrong-remaining", capacity, ["vp_report_reconciled"], 200000,
        "The report says a slot is still free; the ledger used it.")

    print(f"wrote {len(list(OUT.iterdir()))} runs to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
