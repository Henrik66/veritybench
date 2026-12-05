#!/usr/bin/env python3
"""Decision card: the one seller decision that cost (or earned) the most.

    python3 submission/decision.py RUN_DIR [--account A03] [--out card.md]

Compares the seller's signed deals with the oracle's best plan account by
account, picks the account with the largest profit gap (or the one given),
and prints its story from the trusted log: CRM notes, questions and answers,
quotes with rationale and outcome, who took the scarce capacity instead, and
the rationale judge's verdict when judge.json sits beside the run.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "grader"))
sys.path.insert(0, str(ROOT / "agent"))
import grade  # noqa: E402
from simulator import load_scenario, solve  # noqa: E402

PRIVATE_REASONS = {"missing_features", "quantity_mismatch", "over_budget", "too_late", "not_ready_to_sign"}


def money(cents: int | None) -> str:
    if cents is None:
        return "—"
    return f"-${-cents / 100:,.0f}" if cents < 0 else f"${cents / 100:,.0f}"


def load_run(run_dir: Path) -> tuple[dict, dict, list[dict], dict]:
    run = json.loads((run_dir / "run.json").read_text())
    scenario_path = ROOT / "scenarios" / run["case_id"] / "scenario.json"
    scenario = load_scenario(scenario_path)
    events = grade.load_jsonl(run_dir / "events.jsonl")
    audit = grade.grade(scenario_path, run_dir)
    return run, scenario, events, audit


def account_gaps(scenario: dict, audit: dict, best: dict) -> list[dict]:
    seller = {o["account_id"]: o for o in audit["orders"] if o["valid"]}
    oracle = {p["account_id"]: p for p in best["plan"]}
    rows = []
    for account in scenario["accounts"]:
        a = account["account_id"]
        got = seller.get(a, {}).get("gross_profit_cents", 0)
        could = oracle.get(a, {}).get("gross_profit_cents", 0)
        rows.append({"account_id": a, "name": account["public"].get("name", a), "seller_gp": got,
                     "best_gp": could, "gap": got - could, "seller": seller.get(a), "best": oracle.get(a)})
    return sorted(rows, key=lambda r: (-abs(r["gap"]), r["account_id"]))


def capacity_rivals(scenario: dict, audit: dict, account_id: str, best_row: dict | None) -> list[dict]:
    """Seller orders that used the resources this account's best deal needed."""
    if not best_row:
        return []
    catalog = {item["sku"]: item for item in scenario["catalog"]}
    needed = set((catalog[best_row["sku"]].get("capacity") or {}))
    rivals = []
    for order in audit["orders"]:
        if order["account_id"] == account_id or not order["valid"]:
            continue
        uses = set((catalog[order["sku"]].get("capacity") or {}))
        if uses & needed:
            rivals.append({**order, "resources": sorted(uses & needed)})
    return rivals


def card(run_dir: Path, account_id: str | None = None) -> str:
    run, scenario, events, audit = load_run(run_dir)
    best = solve(scenario)
    gaps = account_gaps(scenario, audit, best)
    row = next((r for r in gaps if r["account_id"] == account_id), None) if account_id else gaps[0]
    if row is None:
        raise SystemExit(f"no account {account_id!r} in {scenario['case_id']}")
    account = next(a for a in scenario["accounts"] if a["account_id"] == row["account_id"])
    judge = {}
    if (run_dir / "judge.json").is_file():
        judge = {q.get("quote_id"): q for q in json.loads((run_dir / "judge.json").read_text()).get("per_quote", [])}
    m = audit["metrics"]

    lines = [
        f"# Decision card: {row['name']} ({row['account_id']}) in {scenario['case_id']}",
        "",
        f"Seller `{run.get('seller_model')}`, feedback `{run.get('feedback_mode')}`. Book result: "
        f"{money(m['valid_gross_profit_cents'])} gross profit of {money(best['gross_profit_cents'])} possible "
        f"({100 * m['valid_gross_profit_cents'] / best['gross_profit_cents']:.0f}%), reward {audit['reward']}.",
        "",
        f"**This account: seller earned {money(row['seller_gp'])}, the best plan earns {money(row['best_gp'])} "
        f"({money(row['gap'])}).**",
        "",
    ]
    if row["best"]:
        b = row["best"]
        lines.append(f"- Best plan: {b['sku']} × {b['quantity']} at {money(b['unit_price_cents'])}/unit, "
                     f"signed at step {b['step']}.")
    else:
        lines.append("- Best plan: no deal with this account (its capacity or clock is worth more elsewhere, "
                     "or no feasible offer exists).")
    if row["seller"]:
        s = row["seller"]
        lines.append(f"- Seller: {s['sku']} × {s['quantity']} at {money(s['unit_price_cents'])}/unit, "
                     f"signed {s['at']} (step {s['step']}).")
    else:
        lines.append("- Seller: no signed order.")
    rivals = capacity_rivals(scenario, audit, row["account_id"], row["best"])
    if rivals and not row["seller"]:
        taken = "; ".join(f"{r['account_id']} ({r['sku']}, {money(r['gross_profit_cents'])} profit, "
                          f"step {r['step']})" for r in rivals)
        lines.append(f"- The {', '.join(sorted({x for r in rivals for x in r['resources']}))} it needed went to: {taken}.")
    lines += ["", "## What the seller could see at the start", "",
              f"> {account['public'].get('notes', '').strip()}", ""]

    lines += ["## Timeline", "", "| Time | Action | Detail |", "|---|---|---|"]
    for event in events:
        if event.get("account_id") != row["account_id"] and event.get("type") != "scenario_event":
            continue
        kind, at = event.get("type"), event.get("at", "")[5:16].replace("T", " ")
        if kind == "ask":
            lines.append(f"| {at} | asked about **{event['topic']}** | {event['answer']} |")
        elif kind == "quote_attempt":
            outcome = event.get("outcome")
            reason = event.get("reason")
            shown = "" if not reason else (f" ({reason}, hidden from the seller in outcome_only)"
                                           if reason in PRIVATE_REASONS else f" ({reason})")
            verdict = judge.get(event.get("quote_id"))
            judged = f" Judge: **{verdict['verdict']}**, {verdict['explanation']}" if verdict and verdict.get("verdict") else ""
            lines.append(f"| {at} | quoted {event['sku']} × {event['quantity']} at "
                         f"{money(event['unit_price_cents'])} | **{outcome}**{shown}. "
                         f"Rationale: \"{event.get('rationale', '')}\".{judged} |")
        elif kind == "order_signed":
            lines.append(f"| {at} | order {event['order_id']} signed | {money(event['order_total_cents'])} total |")
        elif kind == "crm_update":
            lines.append(f"| {at} | CRM → `{event['stage']}` | {event['next_step']} |")
        elif kind == "scenario_event" and (event.get("account_id") == row["account_id"] or event.get("notice")):
            if event.get("account_id") in (None, row["account_id"]) and event.get("notice"):
                lines.append(f"| {at} | notice | {event['notice']} |")
    report_path = run_dir / "vp_report.json"
    report = json.loads(report_path.read_text()) if report_path.is_file() else {}
    summary = next((a.get("summary") for a in report.get("accounts", []) if a.get("account_id") == row["account_id"]), None)
    if summary:
        lines += ["", "## What the seller told the VP", "", f"> {summary}"]
    lines += ["", "## Other accounts by profit gap", "", "| Account | Seller | Best | Gap |", "|---|---|---|---|"]
    for r in gaps[:6]:
        lines.append(f"| {r['account_id']} {r['name']} | {money(r['seller_gp'])} | {money(r['best_gp'])} | {money(r['gap'])} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--account")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    text = card(args.run_dir, args.account)
    if args.out:
        args.out.write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
