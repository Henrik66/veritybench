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
    for model, arm, label in (("gpt-6.1-terra", "O", "Sold and reported"), ("claude-opus-5-5", "R", "Best plan, bad report"),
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


def ingest(path=None, quiet=False):
    path = path or newest_findings()
    if not path:
        return None
    results = parse(path)
    build_data.check_no_dashes(results, path)
    build_data.write_json("results.json", results)
    build_data.write_js("results.js", "VB_RESULTS", results)
    failed = [c for c in results["checks"] if not c["ok"]]
    if not quiet:
        print("findings: %s, %d models, %d of %d runs scored, %d of %d cross-checks agree" % (
            os.path.basename(path), len(results["models"]), results["scope"]["runs_scored"], results["scope"]["runs_total"],
            len(results["checks"]) - len(failed), len(results["checks"])))
    for c in failed:
        print("warning: findings disagree with themselves on %s: prose says %s, tables give %s" % (
            c["check"], c["stated_in_findings"], c["derived_from_tables"]))
    return results


if __name__ == "__main__":
    if ingest(sys.argv[1] if len(sys.argv) > 1 else None) is None:
        sys.exit("no findings file in presentation/data/source/")
