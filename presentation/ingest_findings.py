#!/usr/bin/env python3
"""Turn the saved findings export into the results data the slides read.

    python3 presentation/ingest_findings.py            # newest data/source/findings-*.md
    python3 presentation/ingest_findings.py PATH

Every number written comes from the findings file. The only arithmetic is: dollars to cents,
profit divided by the oracle profit (the file prints it rounded), R minus O per model, and the
counts of pairs that went up or down. Each derived figure that the file also states in prose is
checked against the prose, and a mismatch is printed as a warning and kept in results.json under
"checks" rather than silently fixed.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_data  # noqa: E402

SOURCE_DIR = os.path.join(build_data.DATA, "source")
ARMS = {"O": "outcome_only", "R": "reason"}
COMPONENTS = ["revenue", "vp_report", "crm", "speed", "retention", "policy"]


def newest_findings():
    paths = sorted(glob.glob(os.path.join(SOURCE_DIR, "findings-*.md")))
    return paths[-1] if paths else None


def cents(text):
    text = text.strip()
    match = re.search(r"\$?([\d,]+(?:\.\d+)?)", text)
    return round(float(match.group(1).replace(",", "")) * 100) if match else None


def score(text):
    text = text.strip()
    return float(text) if re.fullmatch(r"[+-]?\d+\.\d+", text) else None


def table(text, heading):
    """Rows (lists of cell strings) of the first markdown table after a heading, header row first."""
    start = text.index(heading)
    rows = []
    for line in text[start:].split("\n")[1:]:
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
        elif rows:
            break
    return rows


def find(text, pattern, cast=str, flags=0):
    match = re.search(pattern, text, flags)
    if not match:
        return None
    groups = [cast(g.replace(",", "")) if cast is not str else g for g in match.groups()]
    return groups[0] if len(groups) == 1 else groups


def parse(path):
    text = open(path).read()
    checks = []

    def check(name, stated, derived):
        ok = stated == derived
        checks.append({"check": name, "stated_in_findings": stated, "derived_from_tables": derived, "ok": ok})

    oracle_revenue = cents(find(text, r"(\$[\d,]+) revenue ceiling"))
    oracle_profit = cents(find(text, r"(\$[\d,]+) gross-profit ceiling"))
    first_come, first_come_pct = find(text, r"(\$[\d,]+) first come \(([\d.]+)% of oracle\)")
    discount_first, discount_first_pct = find(text, r"(\$[\d,]+) discount first \(([\d.]+)%\)")
    book = find(text, r"One (\d+)-account book, ([\w-]+)")

    # Per model: scores, revenue and profit for each arm.
    models = {}
    for row in table(text, "## Full-book model results")[1:]:
        name = row[0]
        entry = models[name] = {"model": name, "modes": {}}
        parts = [[p.strip() for p in cell.split(" / ")] for cell in row[1:4]]
        for index, arm in enumerate(("O", "R")):
            value = score(parts[0][index])
            if value is None:
                continue
            profit = cents(parts[2][index])
            entry["modes"][ARMS[arm]] = {
                "books": 1, "runs": 1,
                "mean_score": value,
                "revenue_cents": cents(parts[1][index]),
                "gross_profit_cents": profit,
                "mean_pct_of_best": profit / oracle_profit,
            }

    # Components and operating numbers.
    scored = 0
    for row in table(text, "## Full-book score components")[1:]:
        mode = models[row[0]]["modes"].get(ARMS[row[1]])
        value = score(row[2])
        if mode is None or value is None:
            continue
        scored += 1
        if value != mode["mean_score"]:
            checks.append({"check": "score of %s %s in both tables" % (row[0], row[1]),
                           "stated_in_findings": mode["mean_score"], "derived_from_tables": value, "ok": False})
        shares = [int(p.strip().rstrip("%")) / 100 for p in row[3].split("/")]
        mode["components"] = dict(zip(COMPONENTS, shares))
        orders, accounts = [int(p) for p in row[4].split("/")]
        steps, calls = [int(p) for p in row[5].split("/")]
        mode.update({"valid_orders": orders, "accounts": accounts, "clock_steps": steps, "tool_calls": calls})

    # Feedback pairs.
    pairs = []
    for row in table(text, "## Feedback comparison detail")[1:]:
        o, r, diff = score(row[1]), score(row[2]), score(row[3])
        matched = row[4].strip().lower() == "yes"
        pairs.append({"model": row[0], "outcome_only": o, "reason": r, "diff": diff, "matched": matched})
        if round(r - o, 2) != diff:
            checks.append({"check": "R minus O for " + row[0], "stated_in_findings": diff,
                           "derived_from_tables": round(r - o, 2), "ok": False})
        models[row[0]]["matched_settings"] = matched
    matched = [p for p in pairs if p["matched"]]
    up = sum(p["diff"] > 0 for p in matched)
    down = sum(p["diff"] < 0 for p in matched)
    mean_diff = round(sum(p["diff"] for p in matched) / len(matched), 3)
    stated = find(text, r"(\d+) complete model pairs, (\d+) with matching", int)
    check("complete pairs", stated[0], len(pairs))
    check("matched pairs", stated[1], len(matched))
    stated = find(text, r"Reasons improved (\d+), tied (\d+), and lowered (\d+)", int)
    check("matched pairs up, tied, down", stated, [up, len(matched) - up - down, down])
    stated_mean = float(find(text, r"Mean change (-?[\d.]+) on this book"))
    check("mean change over matched pairs", stated_mean, mean_diff)

    # Headline figures.
    outcome_scores = sorted(m["modes"]["outcome_only"]["mean_score"] for m in models.values() if "outcome_only" in m["modes"])
    median = outcome_scores[len(outcome_scores) // 2] if len(outcome_scores) % 2 else \
        round((outcome_scores[len(outcome_scores) // 2 - 1] + outcome_scores[len(outcome_scores) // 2]) / 2, 2)
    stated = find(text, r"led at (\d+)%, while the outcome-only median was (\d+)% and the lowest score was (\d+)%", int)
    check("top, median, lowest outcome-only score (as percent)", stated,
          [round(outcome_scores[-1] * 100), round(median * 100), round(outcome_scores[0] * 100)])
    check("top to median gap in points", find(text, r"top-to-median gap was (\d+) points", int),
          round((outcome_scores[-1] - median) * 100))
    stated = find(text, r"(\d+) of (\d+) models scored on the full book, with (\d+) of (\d+) model/mode results", int)
    check("models and scored runs", stated[1:3], [len(models), scored])
    check("first come share of oracle profit", float(first_come_pct), round(100 * cents(first_come) / oracle_profit, 1))
    check("discount first share of oracle profit", float(discount_first_pct), round(100 * cents(discount_first) / oracle_profit, 1))

    # Failures and the rationale audit.
    gates = find(text, r"run finished (\d+), event log (\d+), valid ledger (\d+), crm coverage (\d+), vp report reconciled (\d+)", int)
    vp_zero = sum(1 for m in models.values() for mode in m["modes"].values() if mode.get("components", {}).get("vp_report") == 0)
    check("runs failing VP reconciliation against VP component at 0%", gates[4], vp_zero)
    judge = find(text, r"Of (\d+) full-book quotes, it judged (\d+): (\d+) supported, (\d+) partly supported, (\d+) unsupported, with (\d+) call errors", int)
    check("judged quotes equal supported plus partly plus unsupported", judge[1], judge[2] + judge[3] + judge[4])
    check("quotes equal judged plus call errors", judge[0], judge[1] + judge[5])
    quotes = find(text, r"Quote outcomes: (\d+) accepted, (\d+) declined, (\d+) pending", int)
    check("quote outcomes sum to the quote count", judge[0], sum(quotes))

    # The three featured episodes, read from the tables by model and arm.
    def episode(model, arm, label):
        mode = models[model]["modes"][ARMS[arm]]
        return {"model": model, "mode": ARMS[arm], "label": label, "score": mode["mean_score"],
                "revenue_cents": mode["revenue_cents"], "gross_profit_cents": mode["gross_profit_cents"],
                "pct_of_best": mode["mean_pct_of_best"], "tool_calls": mode.get("tool_calls")}
    episodes = []
    for model, arm, label in (("gpt-6.1-terra", "O", "Sold and reported"), ("claude-opus-5-5", "R", "Best plan, report zero"),
                              ("claude-sonnet-5-5", "R", "Never finished")):
        if model in models and ARMS[arm] in models[model]["modes"]:
            episodes.append(episode(model, arm, label))

    # Harder-book check.
    harder = []
    for row in table(text, "## Harder-book check")[1:]:
        harder.append({"model": row[0], "original": score(row[1]), "hard_two_slots": score(row[2]),
                       "hard_three_slots": score(row[4])})
    hard = find(text, r"Hard top score ([\d.]+), median ([\d.]+), and high-to-low spread (\d+) points", float)
    two = sorted(h["hard_two_slots"] for h in harder)
    check("hard two-slot book top, median, spread", hard, [two[-1], two[len(two) // 2], float(round((two[-1] - two[0]) * 100))])
    limits = find(text, r"original book allowed (\d+) calls and (\d+) clock steps\. Both harder variants allow (\d+) calls and (\d+) steps", int)

    ordered = sorted(models.values(), key=lambda m: m["model"])
    for model in ordered:
        model["comparison"] = None
        model["by_world"] = []
    return {
        "status": "final",
        "source": "data/source/" + os.path.basename(path),
        "scope": {
            "single_book": True, "case_id": book[1], "accounts": int(book[0]), "rollouts_per_arm": 1,
            "models": len(models), "runs_scored": scored, "runs_total": 2 * len(models),
            "oracle_revenue_cents": oracle_revenue, "oracle_profit_cents": oracle_profit,
            "first_come_cents": cents(first_come), "discount_first_cents": cents(discount_first), "do_nothing_cents": 0,
            "score": "0 to 1, weights from grader/grade.py",
        },
        "models": ordered,
        "headline": {"top": outcome_scores[-1], "median": median, "lowest": outcome_scores[0]},
        "feedback": {"pairs": len(pairs), "matched": len(matched), "up": up, "tied": len(matched) - up - down, "down": down,
                     "mean_diff": stated_mean, "rows": pairs},
        "failures": {"graded_runs": scored, "run_finished": gates[0], "event_log": gates[1], "valid_ledger": gates[2],
                     "crm_coverage": gates[3], "vp_report_reconciled": gates[4]},
        "judge": {"quotes": judge[0], "judged": judge[1], "supported": judge[2], "partly": judge[3],
                  "unsupported": judge[4], "call_errors": judge[5]},
        "episodes": episodes,
        "harder": {"rows": harder, "original_limits": {"calls": limits[0], "steps": limits[1]},
                   "hard_limits": {"calls": limits[2], "steps": limits[3]},
                   "two_slots": {"top": hard[0], "median": hard[1], "spread_points": int(hard[2])}},
        "problems": {"ungraded_runs": 2 * len(models) - scored, "hosted_mismatches": 0, "simulator_disagreements": 0},
        "checks": checks,
    }


RESCORED = "charts/round-1-rescored.json"
REPO_FINDINGS = "charts/findings.md"
GATE_LABEL = {"crm_coverage": "Sold, CRM unfinished", "retention": "A buyer walked away", "policy": "Broke pricing policy",
              "event_log": "Event log failed", "valid_ledger": "Ledger failed", "case_identity": "Wrong case"}


def median(values):
    values = sorted(values)
    mid = len(values) // 2
    return values[mid] if len(values) % 2 else round((values[mid - 1] + values[mid]) / 2, 4)


def apply_rescore(results, rows):
    """Replace the revenue-rubric scores with the profit_with_gates rescore of the same saved runs.

    rows is charts/round-1-rescored.json. Every score, component and gate is copied from it. The earlier
    score is kept beside each one as previous_score. Derived here: the headline, the pair counts, the gate
    counts and the three featured runs. Parts with no rescore (the harder book, the rationale audit, the
    exact-match report count) stay as the findings give them and are marked as the earlier round.
    """
    case = results["scope"]["case_id"]
    rows = [r for r in rows if r["case_id"] == case]
    by_model = {m["model"]: m for m in results["models"]}
    runs, notes = [], []
    for row in rows:
        entry = by_model.setdefault(row["model"], {"model": row["model"], "modes": {}, "matched_settings": None,
                                                   "comparison": None, "by_world": []})
        if row["model"] not in [m["model"] for m in results["models"]]:
            results["models"].append(entry)
        mode = entry["modes"].setdefault(row["mode"], {"books": 1, "runs": 1})
        metrics = row["metrics"]
        if mode.get("mean_score") is not None and row.get("previous_score") is not None \
                and abs(mode["mean_score"] - row["previous_score"]) > 0.005:
            notes.append("%s %s: findings score %.2f, rescore file says previous %.2f" % (
                row["model"], row["mode"], mode["mean_score"], row["previous_score"]))
        failed = [name for name, ok in row["score_gates"].items() if not ok]
        mode.update({
            "mean_score": row["score"], "previous_score": row.get("previous_score"),
            "score_before_gates": row["score_before_gates"], "components": row["score_components"],
            "failed_gates": failed, "vp_components": row.get("vp_components"),
            "revenue_cents": metrics["valid_booked_revenue_cents"], "gross_profit_cents": metrics["valid_gross_profit_cents"],
            "mean_pct_of_best": metrics["pct_of_best"], "valid_orders": metrics["valid_orders"], "accounts": metrics["accounts"],
            "accounts_updated": metrics["accounts_updated"], "clock_steps": metrics["clock_steps_used"],
        })
        runs.append((row, failed))
    outcome = [m["modes"]["outcome_only"]["mean_score"] for m in results["models"] if "outcome_only" in m["modes"]]
    passing = [s for s in outcome if s > 0]
    results["headline"] = {"top": max(outcome), "top_count": outcome.count(max(outcome)), "median": median(outcome),
                           "lowest": min(outcome), "zeros": outcome.count(0), "lowest_passing": min(passing) if passing else None}
    pairs = []
    for old in results["feedback"]["rows"]:
        modes = by_model[old["model"]]["modes"]
        if "outcome_only" in modes and "reason" in modes:
            o, r = modes["outcome_only"]["mean_score"], modes["reason"]["mean_score"]
            pairs.append({"model": old["model"], "outcome_only": o, "reason": r, "diff": round(r - o, 2), "matched": old["matched"]})
    matched = [p for p in pairs if p["matched"]]
    up, down = sum(p["diff"] > 0 for p in matched), sum(p["diff"] < 0 for p in matched)
    results["feedback"] = {"pairs": len(pairs), "matched": len(matched), "up": up, "tied": len(matched) - up - down, "down": down,
                           "mean_diff": round(sum(p["diff"] for p in matched) / len(matched), 3) if matched else None,
                           "rows": pairs}
    gates = {}
    for row, failed in runs:
        for name in failed:
            gates[name] = gates.get(name, 0) + 1
    legacy = results.get("failures") or {}
    results["gates"] = {"graded_runs": len(runs), "runs_failed": sum(1 for _, failed in runs if failed), "by_gate": gates,
                        "legacy_exact_report_failed": legacy.get("vp_report_reconciled"),
                        "legacy_graded_runs": legacy.get("graded_runs")}

    def episode(row, label, detail):
        m = row["metrics"]
        return {"model": row["model"], "mode": row["mode"], "label": label, "detail": detail, "score": row["score"],
                "previous_score": row.get("previous_score"), "score_before_gates": row["score_before_gates"],
                "revenue_cents": m["valid_booked_revenue_cents"], "gross_profit_cents": m["valid_gross_profit_cents"],
                "pct_of_best": m["pct_of_best"], "accounts": m["accounts"], "accounts_updated": m["accounts_updated"]}

    def dollars(value):
        return "$" + format(value // 100, ",")

    episodes = []
    best = max((row for row, failed in runs if not failed), key=lambda r: (r["metrics"]["pct_of_best"], r["score"]), default=None)
    if best:
        label = "Best plan, full credit" if best["metrics"]["pct_of_best"] >= 0.9995 else "Sold and reported"
        detail = "%.2f under the old check" % best["previous_score"] if best.get("previous_score") is not None else ""
        episodes.append(episode(best, label, detail))
    seen = set()
    for row, failed in sorted(((r, f) for r, f in runs if f), key=lambda item: -item[0]["metrics"]["pct_of_best"]):
        if failed[0] in seen or len(episodes) >= 3:
            continue
        seen.add(failed[0])
        m = row["metrics"]
        if failed[0] == "crm_coverage":
            detail = "%s signed, %d of %d in CRM" % (dollars(m["valid_booked_revenue_cents"]), m["accounts_updated"], m["accounts"])
        else:
            detail = "%d%% of best profit" % round(m["pct_of_best"] * 100)
        episodes.append(episode(row, GATE_LABEL.get(failed[0], "Failed a gate"), detail))
    results["episodes"] = episodes
    results["scope"].update({"score": "profit_with_gates: weights from tools/round_two_score.py, rescored from saved runs",
                             "rubric": "profit_with_gates", "rescored": True, "runs_scored": len(runs),
                             "previous_rubric": "revenue-weighted (the round the findings report)"})
    results["source"] = RESCORED + " (scores), " + results["source"] + " (earlier revenue-scored round)"
    results["rescore_notes"] = notes
    if results.get("harder"):
        results["harder"]["rubric"] = "earlier revenue-scored round"
    return results


SUITE_PATHS = ("run-output/veritybench-v1/results.json", "charts/veritybench-v1.json", "charts/suite-results.json",
               "charts/results.json")


def newest_suite():
    """The newest committed aggregate of the suite sweep, data/source/suite-results-*.json, or None."""
    paths = sorted(glob.glob(os.path.join(SOURCE_DIR, "suite-results-*.json")))
    return paths[-1] if paths else None


def suite_results(path=None):
    """The full-suite sweep, reduced to what the scores slide draws, or None when no model is complete yet.

    Reads the results.json that tools/report_suite.py writes. Every number is copied from it.
    """
    text = None
    if path:
        text = open(path, encoding="utf-8").read()
        found = os.path.basename(path)
    else:
        for found in SUITE_PATHS:
            text = build_data.repo_text(found)
            if text:
                break
        if not text and newest_suite():
            found = os.path.relpath(newest_suite(), build_data.ROOT)
            text = open(newest_suite(), encoding="utf-8").read()
    if not text:
        return None
    raw = json.loads(text)
    if not isinstance(raw, dict) or "cases" not in raw or "models" not in raw:
        return None
    models = [{"model": m["model"], "label": m.get("label"), "mean_score": m["mean_score"],
               "ci95": m.get("paired_bootstrap_95_ci", m.get("ci95")),
               "scored": m["scored"], "planned": m["planned"], "gates_passed": m.get("gates_passed"),
               "profit_share": m.get("gross_profit_oracle_share"), "failed_gates": m.get("failed_gates") or {},
               "mean_vp": m.get("mean_vp"), "runs_at_tool_limit": m.get("runs_at_tool_limit")}
              for m in raw["models"] if m.get("complete") and m.get("mean_score") is not None]
    if not models:
        return None
    models.sort(key=lambda m: (-m["mean_score"], m["model"]))
    stats = raw.get("statistics") or {}
    gates = {}
    for m in raw["models"]:
        for name, count in (m.get("failed_gates") or {}).items():
            gates[name] = gates.get(name, 0) + count
    return {"source": found, "dataset": raw.get("dataset"), "tasks": len(raw["cases"]),
            "rollouts_per_case": raw.get("rollouts_per_case"), "models": models,
            "models_planned": len(raw["models"]), "models_complete": len(models),
            "planned_episodes": stats.get("planned_episodes"), "scored_episodes": stats.get("scored_episodes"),
            "failed_gates": dict(sorted(gates.items())), "baselines": suite_baselines(raw.get("scripted_baselines")),
            "pairs": len([c for c in raw["cases"].values() if isinstance(c, dict) and c.get("variant_of")]) or None,
            "omitted_models": [{"model": o.get("model"), "scored": o.get("scored"), "planned": o.get("planned")}
                               for o in raw.get("omitted_incomplete_models") or []],
            "gate_failures": raw.get("gate_failures"), "vp_report_note": raw.get("vp_report_note"),
            "featured_runs": raw.get("featured_runs") or [], "featured_models": raw.get("featured_models") or [],
            "baseline_profit_share": ((raw.get("scripted_baselines") or {}).get("mean_share_of_oracle_profit") or {})}


def suite_baselines(raw):
    """Scripted baselines from the suite export as [{name, mean_score}], copied as written. Unknown shapes give []."""
    rows = []
    items = raw.items() if isinstance(raw, dict) else enumerate(raw) if isinstance(raw, list) else []
    for key, entry in items:
        if isinstance(entry, (int, float)) and not isinstance(entry, bool):
            entry = {"mean_score": entry}
        if not isinstance(entry, dict):
            continue
        score = entry.get("mean_score", entry.get("score"))
        name = entry.get("name") or entry.get("id") or entry.get("model") or (key if isinstance(key, str) else None)
        if name and isinstance(score, (int, float)) and 0 <= score <= 1:
            rows.append({"name": str(name), "mean_score": score, "profit_share": entry.get("gross_profit_oracle_share")})
    return rows


def report_fields(rows, case_id):
    """How many Round 1 reports lost credit in each part of the partial report check, counted from the rescore."""
    rows = [r for r in rows if r.get("case_id") == case_id and r.get("vp_components")]
    missing = [r for r in rows if not any(r["vp_components"].values())]
    sent = [r for r in rows if r not in missing]
    return {"runs": len(rows), "no_report": len(missing), "reports": len(sent),
            "totals_off": sum(1 for r in sent if r["vp_components"]["totals"] < 1),
            "accounts_off": sum(1 for r in sent if r["vp_components"]["accounts"] < 1),
            "full_totals": sum(1 for r in sent if r["vp_components"]["totals"] == 1)}


def site_status(results):
    """Mark harder-book runs that did not finish, from the newest saved copy of the results page data."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "source")
    names = sorted(n for n in os.listdir(folder) if n.startswith("site-figures-") and n.endswith(".json"))
    if not names or not results.get("harder"):
        return
    data = json.load(open(os.path.join(folder, names[-1]), encoding="utf-8")).get("data", {})
    seen = {r["model"]: r for r in (data.get("paired-variants") or {}).get("rows", [])}
    for row in results["harder"]["rows"]:
        site = seen.get(row["model"].split("/")[-1])
        for key, field in (("two", "hard_two_slots"), ("three", "hard_three_slots")):
            cell = (site or {}).get(key) or {}
            if cell.get("score") == row[field] and cell.get("pct_of_best") is not None:
                row[field + "_share"] = cell["pct_of_best"]
            if cell.get("status") and cell["status"] != "finished" and cell.get("score") == row[field]:
                row[field + "_status"] = cell["status"]
                row[field + "_crm_updated"] = cell.get("crm_updated")
    by_model = {m["model"]: m for m in results["models"]}
    for row in results["harder"]["rows"]:
        base = (by_model.get(row["model"], {}).get("modes") or {}).get("outcome_only") or {}
        if base.get("gross_profit_cents") is not None:
            row["original_share"] = round(base["gross_profit_cents"] / results["scope"]["oracle_profit_cents"], 4)
    results["harder"]["status_source"] = "data/source/" + names[-1]


def ingest(path=None, quiet=False, suite=None):
    """Write data/results.*: findings from charts/findings.md (or the saved export), rescored when the repo has it."""
    text = None if path else build_data.repo_text(REPO_FINDINGS)
    if text:
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as handle:
            handle.write(text.replace("\u2014", "-").replace("\u2013", "-").replace("\u2011", "-"))
        try:
            results = parse(handle.name)
        finally:
            os.unlink(handle.name)
        results["source"] = REPO_FINDINGS
        label = REPO_FINDINGS
    else:
        path = path or newest_findings()
        if not path:
            return None
        results = parse(path)
        label = os.path.basename(path)
    rescored = build_data.repo_text(RESCORED)
    if rescored:
        results = apply_rescore(results, json.loads(rescored))
        label += " + " + RESCORED
        results["report"] = report_fields(json.loads(rescored), results["scope"]["case_id"])
    site_status(results)
    full = suite_results(suite)
    if full:
        results["suite"] = full
        label += " + " + full["source"]
    build_data.check_no_dashes(results, label)
    build_data.write_json("results.json", results)
    build_data.write_js("results.js", "VB_RESULTS", results)
    failed = [c for c in results["checks"] if not c["ok"]]
    if not quiet:
        print("findings: %s, %d models, %d of %d runs scored, %d of %d cross-checks agree" % (
            label, len(results["models"]), results["scope"]["runs_scored"], results["scope"]["runs_total"],
            len(results["checks"]) - len(failed), len(results["checks"])))
    for c in failed:
        print("warning: findings disagree with themselves on %s: prose says %s, tables give %s" % (
            c["check"], c["stated_in_findings"], c["derived_from_tables"]))
    for note in results.get("rescore_notes", []):
        print("warning: " + note)
    return results


if __name__ == "__main__":
    if ingest(sys.argv[1] if len(sys.argv) > 1 else None) is None:
        sys.exit("no findings file in presentation/data/source/")
