#!/usr/bin/env python3
"""Check the whole benchmark offline with one command.

    python3 verify.py        (or: make verify)

Needs Python 3.10 or newer. Uses no API key and no network. It calls the
existing entry points (the simulator, the grader, the fixture runs, the
scripted baselines and the unit test suites) and reimplements none of them.
Exit code is 0 only when every step passes.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "agent"))
sys.path.insert(0, str(ROOT))

SCENARIOS = ROOT / "scenarios"
RUNS = ROOT / "evaluation-fixtures" / "runs"
# Each suite as its owner runs it: (label, extra PYTHONPATH, unittest arguments).
SUITES = [
    ("tests/ (simulator, books)", None, ["discover", "-s", "tests"]),
    ("grader/ (grader, judge)", None, ["grader.test_grade", "grader.test_judge"]),
    ("submission/ (results table)", None, ["submission.test_results"]),
    ("tools/ (seller, packaging)", "agent", ["discover", "-s", "tools"]),
]


class Failed(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Failed(message)


def dollars(cents):
    return "${:,.0f}".format(cents / 100)


def book_paths():
    return sorted(p for p in SCENARIOS.glob("*/scenario.json") if not p.parent.name.startswith("_"))


def is_scored(case_id):
    return not case_id.startswith(("fixture-", "practice-"))


def run_suite(extra_path, arguments):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    if extra_path:
        env["PYTHONPATH"] = os.pathsep.join(filter(None, [extra_path, env.get("PYTHONPATH")]))
    done = subprocess.run([sys.executable, "-m", "unittest", *arguments], cwd=ROOT, env=env,
                          capture_output=True, text=True)
    output = done.stdout + done.stderr
    ran = re.search(r"Ran (\d+) tests?", output)
    count = int(ran.group(1)) if ran else 0
    if done.returncode != 0 or count == 0:
        raise Failed("exit %d\n%s" % (done.returncode, output[-3000:]))
    return count


def check_tests():
    counts = [run_suite(extra, arguments) for _, extra, arguments in SUITES]
    return "%d tests in %d suites (%s)" % (sum(counts), len(counts), " + ".join(map(str, counts)))


def check_books():
    from simulator import lint_scenario, load_scenario
    scored, other, worlds, sizes = 0, 0, set(), set()
    for path in book_paths():
        scenario = load_scenario(path)  # validates the schema
        case_id = scenario["case_id"]
        need(case_id == path.parent.name, "%s: case_id %r differs from its folder" % (path, case_id))
        if not is_scored(case_id):
            other += 1
            continue
        warnings = lint_scenario(scenario)
        need(not warnings, "%s: lint warnings: %s" % (case_id, "; ".join(warnings)))
        scored += 1
        worlds.add(scenario["company"]["name"])
        sizes.add(len(scenario["accounts"]))
    need(scored > 0, "no scored books found")
    return "%d scored books valid with no lint warnings, %d seller companies, %s accounts each, plus %d fixture and practice books" % (
        scored, len(worlds), " or ".join(map(str, sorted(sizes))), other)


def check_oracles():
    from simulator import load_scenario, solve
    stored = json.loads((ROOT / "grader" / "oracles.json").read_text())
    differ = 0
    for path in book_paths():
        scenario = load_scenario(path)
        case_id = scenario["case_id"]
        profit = solve(scenario)
        revenue = solve(scenario, objective="revenue")
        entry = stored.get(case_id)
        need(entry is not None, "%s: no entry in grader/oracles.json" % case_id)
        need(entry["gross_profit_cents"] == profit["gross_profit_cents"],
             "%s: stored best profit differs from solve()" % case_id)
        need(entry["best_revenue_cents"] == revenue["booked_revenue_cents"],
             "%s: stored best revenue differs from solve(objective='revenue')" % case_id)
        if is_scored(case_id) and profit["gross_profit_cents"] != revenue["gross_profit_cents"]:
            differ += 1
    return "grader/oracles.json matches solve() for profit and for revenue on %d books; the two best plans earn different profit on %d scored books" % (
        len(book_paths()), differ)


def replay(scenario, trace_path):
    from simulator import Simulator
    sim = Simulator(scenario)
    for action in json.loads(trace_path.read_text()):
        sim.apply(action)
    return sim.summary()


def check_traces():
    from simulator import load_scenario, solve
    reached = 0
    for path in book_paths():
        scenario = load_scenario(path)
        case_id = scenario["case_id"]
        if not is_scored(case_id):
            continue
        trace = path.with_name("reference_trace.json")
        need(trace.is_file(), "%s: no reference_trace.json" % case_id)
        summary = replay(scenario, trace)
        best = solve(scenario)["gross_profit_cents"]
        need(summary["finished"], "%s: reference trace does not finish" % case_id)
        need(summary["gross_profit_cents"] == best, "%s: reference trace earns %s, best is %s" % (
            case_id, dollars(summary["gross_profit_cents"]), dollars(best)))
        reached += 1
    # The two-account fixture has a deliberately weaker reference and a best alternate.
    fixture_path = SCENARIOS / "fixture-two-account" / "scenario.json"
    fixture = load_scenario(fixture_path)
    weaker = replay(fixture, fixture_path.with_name("reference_trace.json"))
    best = replay(fixture, fixture_path.with_name("alternate_trace.json"))
    need(weaker["finished"] and best["finished"], "fixture traces do not finish")
    need(best["gross_profit_cents"] == solve(fixture)["gross_profit_cents"], "fixture alternate trace misses the best profit")
    need(weaker["gross_profit_cents"] < best["gross_profit_cents"], "fixture reference trace should earn less than the alternate")
    return "%d of %d scored reference traces replay to the best profit; fixture traces earn %s and %s (best)" % (
        reached, reached, dollars(weaker["gross_profit_cents"]), dollars(best["gross_profit_cents"]))


def check_fixtures():
    from grader import grade as grader
    good = bad = 0
    expected_files = sorted(RUNS.glob("*/expected.json"))
    need(expected_files, "no fixture runs under evaluation-fixtures/runs")
    for path in expected_files:
        expected = json.loads(path.read_text())
        audit = grader.grade(SCENARIOS / expected["case_id"] / "scenario.json", path.parent)
        failed = sorted(name for name, result in audit["gates"].items() if not result["pass"])
        name = path.parent.name
        need(failed == sorted(expected["failed_gates"]), "%s: failed gates %s, expected %s" % (name, failed, expected["failed_gates"]))
        need(audit["reward"] == expected["reward"], "%s: reward %s, expected %s" % (name, audit["reward"], expected["reward"]))
        need(audit["metrics"]["gross_profit_cents"] == expected["gross_profit_cents"], "%s: gross profit differs" % name)
        need(not audit["simulator_disagreements"] or "valid_ledger" in expected["failed_gates"],
             "%s: grader and simulator disagree on a quote" % name)
        if expected["failed_gates"]:
            bad += 1
        else:
            good += 1
    need(good and bad, "expected both passing and forged fixture runs")
    return "%d fixture runs regraded: %d honest runs pass every check, %d forged runs each fail their intended check" % (
        good + bad, good, bad)


def check_baselines():
    done = subprocess.run([sys.executable, str(SCENARIOS / "_baselines" / "run_baselines.py"), "--json"],
                          cwd=ROOT, capture_output=True, text=True,
                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    need(done.returncode == 0, "run_baselines.py exit %d\n%s" % (done.returncode, done.stderr[-2000:]))
    rows = [row for row in json.loads(done.stdout) if is_scored(row["case_id"])]
    need(rows, "no baseline rows")
    sellers = [key for key in rows[0] if key not in ("case_id", "oracle")]
    parts = []
    for seller in sellers:
        shares = []
        for row in rows:
            need(0 <= row[seller] <= row["oracle"], "%s: %s earns more than the best plan or less than zero" % (row["case_id"], seller))
            shares.append(row[seller] / row["oracle"])
        if seller == "do_nothing":
            need(not any(shares), "do_nothing earned profit")
        parts.append("%s %.1f%%" % (seller, 100 * sum(shares) / len(shares)))
    return "%d books, mean share of best profit: %s" % (len(rows), ", ".join(parts))


STEPS = [
    ("Unit tests", check_tests),
    ("Books", check_books),
    ("Oracles", check_oracles),
    ("Reference traces", check_traces),
    ("Grader fixtures", check_fixtures),
    ("Scripted baselines", check_baselines),
]


def main():
    if sys.version_info < (3, 10):
        print("verify.py needs Python 3.10 or newer, found %s" % sys.version.split()[0])
        return 2
    started = time.monotonic()
    rows, problems = [], []
    for label, step in STEPS:
        began = time.monotonic()
        try:
            detail, passed = step(), True
        except Failed as error:
            detail, passed = str(error), False
        except Exception:
            detail, passed = traceback.format_exc(), False
        seconds = time.monotonic() - began
        if not passed:
            problems.append((label, detail))
            detail = detail.strip().splitlines()[-1] if detail.strip() else "failed"
        rows.append((label, "PASS" if passed else "FAIL", seconds, detail))
    width = max(len(row[0]) for row in rows)
    print("Verity Bench verification (Python %s, no network, no API key)" % sys.version.split()[0])
    print()
    for label, status, seconds, detail in rows:
        print("%-*s  %s  %5.1fs  %s" % (width, label, status, seconds, detail))
    for label, detail in problems:
        print("\n--- %s ---\n%s" % (label, detail.rstrip()))
    print()
    print("%s: %d of %d steps passed in %.1fs" % (
        "FAIL" if problems else "PASS", len(rows) - len(problems), len(rows), time.monotonic() - started))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
