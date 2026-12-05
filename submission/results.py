#!/usr/bin/env python3
"""Results table for the feedback comparison.

Point it at downloaded Valkyrie runs (`valk run download RUN_ID --output DIR`)
or at plain run folders. Every run is regraded locally with grader/grade.py, so
all runs share one grader version, and checked against the hosted verifier's
audit when one was downloaded.

    python3 submission/results.py run-output/RUN_A run-output/RUN_B --out submission/results

Writes results.md (tables), results.json (everything) and runs.csv (one row
per graded run). Conditions are read from each run.json: seller_model plus
feedback_mode.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "grader"))
sys.path.insert(0, str(ROOT / "agent"))
import grade  # noqa: E402

MODES = ("outcome_only", "reason")
SETTING = re.compile(r"^(?P<setting>.+?)-\d\d(?:-[a-z])?$")


# --------------------------------------------------------------------------
# Collect and grade
# --------------------------------------------------------------------------

def find_run_dirs(paths: list[Path]) -> list[Path]:
    """Every folder holding a run.json, below the given paths."""
    found = []
    for path in paths:
        if (path / "run.json").is_file():
            found.append(path)
        else:
            found.extend(sorted(p.parent for p in path.rglob("run.json")))
    return found


def hosted_audit(run_dir: Path) -> dict | None:
    """The hosted verifier's audit, from a `valk run download` layout, if present."""
    for parent in run_dir.parents:
        candidate = parent / "verifier_output" / "verifier" / "audit.json"
        if candidate.is_file():
            return json.loads(candidate.read_text())
        if parent.name == "agent_output":
            return None
    return None


def grade_run(run_dir: Path) -> dict:
    run = json.loads((run_dir / "run.json").read_text())
    case_id = run.get("case_id")
    scenario_path = ROOT / "scenarios" / str(case_id) / "scenario.json"
    row = {"run_dir": str(run_dir), "case_id": case_id, "seller_model": run.get("seller_model"),
           "feedback_mode": run.get("feedback_mode"), "termination_reason": run.get("termination_reason")}
    if not scenario_path.is_file():
        row["error"] = f"no scenario for case_id {case_id!r}"
        return row
    try:
        audit = grade.grade(scenario_path, run_dir)
    except grade.GradeError as exc:
        row.update(error=str(exc), reward=0)
        return row
    metrics = audit["metrics"]
    row.update(
        reward=audit["reward"],
        validity_passed=audit["validity_passed"],
        performance_score=audit["performance_score"] if run.get("schema_version") == 2 else None,
        vp_report_score=audit["score_components"].get("vp_report"),
        crm_score=audit["score_components"].get("crm"),
        speed_score=audit["score_components"].get("speed"),
        retention_score=audit["score_components"].get("retention"),
        policy_score=audit["score_components"].get("policy"),
        failed_gates=[k for k, v in audit["gates"].items() if not v["pass"]],
        gross_profit_cents=metrics["valid_gross_profit_cents"],  # invalid orders count as lost deals
        booked_revenue_cents=metrics["booked_revenue_cents"],
        best_revenue_cents=metrics.get("best_revenue_cents"),
        revenue_attainment=metrics.get("revenue_attainment"),
        first_sale_minutes=metrics["first_sale_minutes"],
        mean_minutes_to_sale=metrics["mean_minutes_to_sale"],
        buyers_left=metrics["buyers_left"],
        best_gross_profit_cents=metrics.get("best_gross_profit_cents"),
        pct_of_best=metrics.get("pct_of_best"),
        close_rate=metrics["close_rate"],
        valid_orders=metrics["valid_orders"],
        invalid_orders=metrics["invalid_orders"],
        quote_attempts=metrics["quote_attempts"],
        declined_quotes=metrics["declined_quotes"],
        policy_violation_quotes=metrics["policy_violation_quotes"],
        orders=sorted((o["account_id"], o["sku"]) for o in audit["orders"] if o["valid"]),
        simulator_disagreements=len(audit["simulator_disagreements"]),
    )
    judge_path = run_dir / "judge.json"
    if judge_path.is_file():
        judge = json.loads(judge_path.read_text())
        row["rationale_supported_rate"] = judge.get("supported_rate")
    hosted = hosted_audit(run_dir)
    if hosted is not None:
        hosted_gp = (hosted.get("metrics") or {}).get("valid_gross_profit_cents")
        row["hosted_matches"] = hosted.get("reward") == audit["reward"] and hosted_gp == row["gross_profit_cents"]
    return row


# --------------------------------------------------------------------------
# Book facts
# --------------------------------------------------------------------------

def book_info() -> dict[str, dict]:
    info = {}
    for path in sorted(ROOT.glob("scenarios/*/scenario.json")):
        scenario = json.loads(path.read_text())
        case_id = scenario["case_id"]
        match = SETTING.match(case_id)
        company = (scenario.get("company") or {}).get("name")
        info[case_id] = {
            "setting": match.group("setting") if match else case_id,
            "world": company or "fixture",
            "variant_of": scenario.get("variant_of"),
            "variant_change": scenario.get("variant_change"),
            "evaluation": not case_id.startswith(("fixture-", "practice-")),
        }
    return info


def baselines() -> dict[str, dict]:
    script = ROOT / "scenarios" / "_baselines" / "run_baselines.py"
    if not script.is_file():
        return {}
    done = subprocess.run([sys.executable, str(script), "--json"], capture_output=True, text=True, cwd=ROOT)
    if done.returncode != 0:
        print(f"warning: baselines failed: {done.stderr.strip()[:200]}", file=sys.stderr)
        return {}
    return {row["case_id"]: row for row in json.loads(done.stdout)}


def oracle_orders(case_ids: set[str]) -> dict[str, list]:
    from simulator import load_scenario, solve
    plans = {}
    for case_id in case_ids:
        path = ROOT / "scenarios" / case_id / "scenario.json"
        if path.is_file():
            plans[case_id] = sorted((s["account_id"], s["sku"]) for s in solve(load_scenario(path))["plan"])
    return plans


# --------------------------------------------------------------------------
# Statistics
# --------------------------------------------------------------------------

def sign_test(wins: int, losses: int) -> float:
    """Two-sided exact binomial sign test; ties are dropped."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def bootstrap_ci(diffs: list[float], draws: int = 10000, seed: int = 0) -> tuple[float, float]:
    if len(diffs) < 2:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    means = sorted(mean(rng.choices(diffs, k=len(diffs))) for _ in range(draws))
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


def paired(per_book: dict[str, dict[str, float]], a: str, b: str, books: list[str]) -> dict | None:
    """Compare condition b minus condition a on the books both ran."""
    shared = [c for c in books if a in per_book.get(c, {}) and b in per_book.get(c, {})]
    if not shared:
        return None
    diffs = [per_book[c][b] - per_book[c][a] for c in shared]
    wins = sum(d > 1e-9 for d in diffs)
    losses = sum(d < -1e-9 for d in diffs)
    low, high = bootstrap_ci(diffs)
    return {"books": len(shared), "mean_diff": mean(diffs), "ci95": [low, high], "wins": wins,
            "ties": len(shared) - wins - losses, "losses": losses, "sign_test_p": sign_test(wins, losses)}


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

def money(cents) -> str:
    if cents is None:
        return "—"
    return f"-${-cents / 100:,.0f}" if cents < 0 else f"${cents / 100:,.0f}"


def pct(value) -> str:
    return "—" if value is None or (isinstance(value, float) and math.isnan(value)) else f"{100 * value:.1f}%"


def signed_pct(value) -> str:
    return "—" if value is None or math.isnan(value) else f"{100 * value:+.1f} pts"


def mean_metric(rows, field):
    values = [row[field] for row in rows if row.get(field) is not None]
    return mean(values) if values else None


def build(rows: list[dict]) -> dict:
    info = book_info()
    base = baselines()
    graded = [r for r in rows if "error" not in r]
    conditions = sorted({(r["seller_model"], r["feedback_mode"]) for r in graded}, key=lambda c: (str(c[0]), str(c[1])))
    label = {c: f"{c[0]} · {c[1]}" for c in conditions}

    # Mean over repeated trials, per book and condition.
    trials: dict[tuple, list[dict]] = defaultdict(list)
    for r in graded:
        trials[(r["case_id"], (r["seller_model"], r["feedback_mode"]))].append(r)
    cell = {key: {
        "trials": len(rs),
        "gross_profit_cents": mean(r["gross_profit_cents"] for r in rs),
        "pct_of_best": mean(r["pct_of_best"] for r in rs) if all(r["pct_of_best"] is not None for r in rs) else None,
        "valid_runs": sum(r.get("validity_passed", r["reward"] == 1) for r in rs),
        "mean_performance_score": mean_metric(rs, "performance_score"),
        "mean_revenue_attainment": mean_metric(rs, "revenue_attainment"),
        "close_rate": mean(r["close_rate"] for r in rs),
        "orders": [r["orders"] for r in rs],
    } for key, rs in trials.items()}

    books = sorted({r["case_id"] for r in graded})
    eval_books = [c for c in books if info.get(c, {}).get("evaluation")]
    worlds = sorted({info[c]["world"] for c in eval_books})

    summary = {}
    for c in conditions:
        rs = [r for r in graded if (r["seller_model"], r["feedback_mode"]) == c and r["case_id"] in eval_books]
        if not rs:
            continue
        summary[label[c]] = {
            "books": len({r["case_id"] for r in rs}), "runs": len(rs),
            "valid_runs": sum(r.get("validity_passed", r["reward"] == 1) for r in rs),
            "mean_performance_score": mean_metric(rs, "performance_score"),
            "mean_revenue_attainment": mean_metric(rs, "revenue_attainment"),
            "mean_gross_profit_cents": mean(r["gross_profit_cents"] for r in rs),
            "mean_pct_of_best": mean(r["pct_of_best"] for r in rs if r["pct_of_best"] is not None)
            if any(r["pct_of_best"] is not None for r in rs) else None,
            "mean_close_rate": mean(r["close_rate"] for r in rs),
            "invalid_orders": sum(r["invalid_orders"] for r in rs),
            "policy_violation_quotes": sum(r["policy_violation_quotes"] for r in rs),
            "unfinished_runs": sum(r["termination_reason"] not in (None, "finish") for r in rs),
            "rationale_supported_rate": mean(r["rationale_supported_rate"] for r in rs if "rationale_supported_rate" in r)
            if any("rationale_supported_rate" in r for r in rs) else None,
        }

    # Feedback comparison: reason minus outcome_only for each seller model, per world.
    comparisons = []
    for model in sorted({c[0] for c in conditions}, key=str):
        a, b = (model, "outcome_only"), (model, "reason")
        if a not in conditions or b not in conditions:
            continue
        for world in [None, *(worlds if len(worlds) > 1 else [])]:
            scope = [c for c in eval_books if world is None or info[c]["world"] == world]
            per_book = {c: {m: cell[(c, (model, m))]["pct_of_best"] for m in MODES
                            if (c, (model, m)) in cell and cell[(c, (model, m))]["pct_of_best"] is not None}
                        for c in scope}
            result = paired(per_book, "outcome_only", "reason", scope)
            if result:
                comparisons.append({"seller_model": model, "world": world or "all", "metric": "pct_of_best", **result})

    # Paired variants: does the seller's deal set move when the best plan moves?
    variants = []
    pairs = [(info[c]["variant_of"], c) for c in eval_books if info[c].get("variant_of") in books]
    plans = oracle_orders({x for pair in pairs for x in pair}) if pairs else {}
    for base_case, variant in pairs:
        for c in conditions:
            if (base_case, c) not in cell or (variant, c) not in cell:
                continue
            # With repeated trials, compare the first trial of each; the profit delta uses the trial means.
            seller_base, seller_variant = cell[(base_case, c)]["orders"][0], cell[(variant, c)]["orders"][0]
            variants.append({
                "condition": label[c], "base": base_case, "variant": variant,
                "change": info[variant]["variant_change"],
                "best_plan_changed": plans.get(base_case) != plans.get(variant),
                "seller_deals_changed": seller_base != seller_variant,
                "seller_gp_delta_cents": cell[(variant, c)]["gross_profit_cents"] - cell[(base_case, c)]["gross_profit_cents"],
                "best_gp_delta_cents": (base.get(variant, {}).get("oracle") or 0) - (base.get(base_case, {}).get("oracle") or 0),
            })

    return {
        "conditions": [label[c] for c in conditions],
        "summary": summary,
        "comparisons": comparisons,
        "books": [{
            "case_id": c, **info.get(c, {}),
            "best_gross_profit_cents": base.get(c, {}).get("oracle"),
            "baselines": {k: base.get(c, {}).get(k) for k in ("first_come", "discount_first", "do_nothing")},
            "conditions": {label[cond]: {k: v for k, v in cell[(c, cond)].items() if k != "orders"}
                           for cond in conditions if (c, cond) in cell},
        } for c in books],
        "variants": variants,
        "errors": [r for r in rows if "error" in r],
        "hosted_mismatches": [r["run_dir"] for r in graded if r.get("hosted_matches") is False],
        "simulator_disagreements": [r["run_dir"] for r in graded if r.get("simulator_disagreements")],
    }


def render(result: dict) -> str:
    conditions = result["conditions"]
    out = ["# Results", ""]
    n_books = max((s["books"] for s in result["summary"].values()), default=0)
    n_runs = sum(s["runs"] for s in result["summary"].values())
    out += [f"{n_books} evaluation books, {n_runs} graded runs across {len(conditions)} condition(s). "
            "Gross profit counts only valid signed orders; lost or invalid deals contribute zero. "
            "% of best is gross profit over the best achievable profit for the book (simulator oracle).", ""]

    out += ["## Summary", "",
            "| Condition | Books | Runs | Valid runs | Mean score | Revenue % of max | Mean gross profit | Profit % of max | Close rate | "
            "Invalid orders | Policy-violating quotes | Unfinished | Rationale supported |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, s in result["summary"].items():
        score = "—" if s["mean_performance_score"] is None else f"{s['mean_performance_score']:.2f}"
        out.append(f"| {name} | {s['books']} | {s['runs']} | {s['valid_runs']}/{s['runs']} | "
                   f"{score} | {pct(s['mean_revenue_attainment'])} | "
                   f"{money(s['mean_gross_profit_cents'])} | {pct(s['mean_pct_of_best'])} | {pct(s['mean_close_rate'])} | "
                   f"{s['invalid_orders']} | {s['policy_violation_quotes']} | {s['unfinished_runs']} | "
                   f"{pct(s['rationale_supported_rate'])} |")
    out.append("")

    if result["comparisons"]:
        out += ["## Does buyer feedback help? (reason minus outcome_only)", "",
                "| Seller model | Books | Mean difference in % of best | 95% bootstrap CI | Wins / ties / losses | Sign test p |",
                "|---|---|---|---|---|---|"]
        for c in result["comparisons"]:
            scope = "" if c["world"] == "all" else f" ({c['world']} only)"
            out.append(f"| {c['seller_model']}{scope} | {c['books']} | {signed_pct(c['mean_diff'])} | "
                       f"{signed_pct(c['ci95'][0])} to {signed_pct(c['ci95'][1])} | "
                       f"{c['wins']} / {c['ties']} / {c['losses']} | {c['sign_test_p']:.3f} |")
        out.append("")

    out += ["## Per book", "",
            "| Book | World | Best | First-come baseline | Discount-first baseline | "
            + " | ".join(conditions) + " |",
            "|---|---|---|---|---|" + "---|" * len(conditions)]
    for book in result["books"]:
        cells = []
        for cond in conditions:
            c = book["conditions"].get(cond)
            cells.append("—" if c is None else
                         f"{money(c['gross_profit_cents'])} ({pct(c['pct_of_best'])}, valid {c['valid_runs']}/{c['trials']})")
        b = book["baselines"]
        out.append(f"| {book['case_id']} | {book.get('world', '?')} | {money(book['best_gross_profit_cents'])} | "
                   f"{money(b.get('first_come'))} | {money(b.get('discount_first'))} | " + " | ".join(cells) + " |")
    out.append("")

    if result["variants"]:
        out += ["## Paired variants: does the seller react to the changed fact?", "",
                "| Condition | Base → variant | Best plan changed | Seller's deals changed | Seller Δ profit | Best Δ profit |",
                "|---|---|---|---|---|---|"]
        for v in result["variants"]:
            out.append(f"| {v['condition']} | {v['base']} → {v['variant']} | {'yes' if v['best_plan_changed'] else 'no'} | "
                       f"{'yes' if v['seller_deals_changed'] else 'no'} | {money(v['seller_gp_delta_cents'])} | "
                       f"{money(v['best_gp_delta_cents'])} |")
        out.append("")

    problems = []
    if result["errors"]:
        problems += [f"- Could not grade `{e['run_dir']}`: {e['error']}" for e in result["errors"]]
    if result["hosted_mismatches"]:
        problems += [f"- Local grade differs from the hosted verifier: `{p}`" for p in result["hosted_mismatches"]]
    if result["simulator_disagreements"]:
        problems += [f"- Grader and simulator disagree on a quote: `{p}`" for p in result["simulator_disagreements"]]
    if problems:
        out += ["## Integrity problems", "", *problems, ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="+", type=Path, help="downloaded runs or run folders")
    parser.add_argument("--out", type=Path, default=ROOT / "submission" / "results")
    args = parser.parse_args(argv)

    run_dirs = find_run_dirs(args.paths)
    if not run_dirs:
        parser.exit(1, "no run.json found under the given paths\n")
    rows = [grade_run(d) for d in run_dirs]
    result = build(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results.json").write_text(json.dumps(result, indent=2, default=list) + "\n")
    (args.out / "results.md").write_text(render(result) + "\n")
    fields = ["case_id", "seller_model", "feedback_mode", "reward", "validity_passed", "performance_score",
              "booked_revenue_cents", "best_revenue_cents", "revenue_attainment", "vp_report_score", "crm_score",
              "speed_score", "retention_score", "policy_score", "first_sale_minutes", "mean_minutes_to_sale", "buyers_left",
              "gross_profit_cents", "best_gross_profit_cents",
              "pct_of_best", "close_rate", "valid_orders", "invalid_orders", "quote_attempts", "declined_quotes",
              "policy_violation_quotes", "termination_reason", "failed_gates", "hosted_matches",
              "rationale_supported_rate", "run_dir", "error"]
    with (args.out / "runs.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "failed_gates": ";".join(row.get("failed_gates", []))})
    print(render(result))
    print(f"\nwrote {args.out}/results.md, results.json, runs.csv ({len(rows)} runs)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
