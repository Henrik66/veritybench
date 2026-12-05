#!/usr/bin/env python3
"""Refresh every data file the slideshow reads, from the current state of the repo.

    python3 presentation/refresh.py                  # everything
    python3 presentation/refresh.py --results PATH   # use this results.json or results folder
    python3 presentation/refresh.py --awaiting       # put the results slide back to "awaiting runs"

What it reads:
    scenarios/                       books, reference traces, practice transcripts, baseline script
    agent/simulator/                 replays the reference trace and solves for the best plan
    evaluation-fixtures/runs/        grader fixtures (reference and forged runs)
    grader/grade.py                  the score weights
    presentation/img/logos/*.svg     maker marks, listed in data/logos.js
    scenarios/_baselines/gap_report.json   single-deal view against book view (slide 9 and its appendix)
    submission/results/results.json  model results written by submission/results.py, if present
    run-output/                      downloaded runs, regraded with submission/results.py into a
                                     temporary folder when no results.json exists yet
    presentation/data/source/        a findings export (findings-*.md), used through ingest_findings.py
                                     when the repo holds no run folders and no results.json; and the
                                     committed aggregate of the 36-task suite (suite-results-*.json), used
                                     for slides 5, 7, 8 and 9 when no fuller suite results.json is found

What it writes: only files in presentation/data/. It never writes model numbers that did not come
from the results builder. With no results it keeps the "awaiting runs" state.

It ends with a summary of what changed and a warning for any number in the speaker notes or script
that no longer matches the data.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_data  # noqa: E402
import ingest_findings  # noqa: E402

DATA = build_data.DATA
FILES = ["baselines.json", "replay.json", "story.json", "data.js", "logos.js", "results.json", "results.js"]


def digest(name):
    path = os.path.join(DATA, name)
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def load(name):
    path = os.path.join(DATA, name)
    if not os.path.isfile(path):
        return {}
    try:
        return build_data.read_json(path)
    except ValueError:
        return {}


def facts():
    """The headline numbers the slides show, for the before and after comparison."""
    story, baselines, results = load("story.json"), load("baselines.json"), load("results.json")
    counts = story.get("counts", {})
    replay = load("replay.json")
    out = {
        "evaluation books": counts.get("evaluation_books"),
        "worlds": counts.get("worlds"),
        "variant books": counts.get("variant_books"),
        "accounts per book": "%s to %s" % (counts.get("accounts_min"), counts.get("accounts_max")),
        "first come, share of best": share_range(counts, "first_come"),
        "discount first, share of best": share_range(counts, "discount_first"),
        "replay": "%s, %s actions, final profit %s" % (
            (replay.get("scenario") or {}).get("case_id"), len(replay.get("steps", [])),
            dollars((replay.get("final") or {}).get("gross_profit_cents"))),
        "trap": "%s against %s" % (dollars(((story.get("trap") or {}).get("greedy") or {}).get("profit_cents")),
                                   dollars(((story.get("trap") or {}).get("best") or {}).get("profit_cents"))),
        "reference runs at best profit": "%s of %s" % ((story.get("grader") or {}).get("good_runs_at_best"),
                                                       (story.get("grader") or {}).get("good_runs")),
        "forged runs": len((story.get("grader") or {}).get("forged", [])),
        "score weights": (story.get("grader") or {}).get("weights"),
        "deal view against book view": gap_line(story.get("gap")),
        "books in baselines.json": len(baselines.get("books", [])),
        "model results": results_line(results),
        "full suite": suite_line(results.get("suite")),
    }
    return out


def gap_line(gap):
    if not gap:
        return "no scenarios/_baselines/gap_report.json"
    rows = {s["key"]: s for s in gap["sellers"]}
    parts = []
    for key in ("per_deal_expert", "reference_trace", "per_deal_expert_briefed", "greedy_by_value_briefed"):
        row = rows.get(key)
        if row:
            parts.append("%s wins %.0f%% of quoted deals, %.1f%% price capture, %.0f%% of best profit" % (
                row["label"], 100 * row["deal_win_rate"], 100 * row["price_capture"], 100 * row["share_of_best_profit"]))
    return "%d books; %s" % (gap["books"], "; ".join(parts))


def share_range(counts, key):
    low, high = counts.get(key + "_share_min"), counts.get(key + "_share_max")
    return None if low is None else "%.0f%% to %.0f%%" % (100 * low, 100 * high)


def dollars(cents):
    return None if cents is None else "$" + format(round(cents / 100), ",")


def results_line(results):
    if not build_data.has_runs(results):
        return "awaiting runs"
    parts = []
    for model in results["models"]:
        modes = ", ".join("%s %s" % (mode, "n/a" if row.get("mean_score") is None else "%.2f" % row["mean_score"])
                          for mode, row in sorted(model["modes"].items()))
        parts.append("%s (%s)" % (model["model"], modes))
    return "%d model(s) from %s, scores: %s" % (len(parts), results.get("source"), "; ".join(parts))


def suite_line(suite):
    if not suite:
        return "none"
    gates = suite.get("gate_failures") or {}
    top, low = suite["models"][0], suite["models"][-1]
    return "%s: %d tasks, %d models, %s of %s runs scored, top %s %.4f, bottom %s %.4f, %s runs zeroed by a gate" % (
        suite["source"], suite["tasks"], len(suite["models"]), suite.get("scored_episodes"), suite.get("planned_episodes"),
        top["model"], top["mean_score"], low["model"], low["mean_score"], gates.get("episodes_failed_any_gate"))


def find_results(explicit):
    """Return (path to a results.json, note), or (None, note) when there are no model results."""
    if explicit:
        path = os.path.join(explicit, "results.json") if os.path.isdir(explicit) else explicit
        if not os.path.isfile(path):
            raise SystemExit("no results.json at %s" % explicit)
        return path, "given on the command line"
    built = os.path.join(ROOT, "submission", "results", "results.json")
    if os.path.isfile(built):
        return built, "written by submission/results.py"
    runs = os.path.join(ROOT, "run-output")
    if os.path.isdir(runs) and any("run.json" in files for _, _, files in os.walk(runs)):
        out = tempfile.mkdtemp(prefix="verity-results-")
        done = subprocess.run([sys.executable, os.path.join(ROOT, "submission", "results.py"), runs, "--out", out],
                              capture_output=True, text=True, cwd=ROOT)
        path = os.path.join(out, "results.json")
        if done.returncode == 0 and os.path.isfile(path):
            return path, "regraded from run-output/ (temporary folder, nothing written under submission/)"
        print("warning: submission/results.py failed on run-output/, results left as they were:\n" + done.stderr[-600:])
        return None, "results builder failed"
    return None, "no submission/results/results.json and no runs under run-output/"


def stale_numbers(counts):
    """Flag hand-written text that states a book count different from the data."""
    warnings = []
    books = counts.get("evaluation_books")
    tasks = (load("story.json").get("suite") or {}).get("tasks")    # the 36 benchmark tasks are books too
    for name in ("NOTES.md", "SCRIPT.md", "index.html"):
        path = os.path.join(HERE, name)
        if not os.path.isfile(path):
            continue
        text = open(path).read()
        if name == "index.html":      # only the hand-written speaker notes; bound numbers update themselves
            text = " ".join(re.findall(r'<p class="note"[^>]*>(.*?)</p>', text, re.S))
        for match in re.finditer(r"\b(\d+) (?:evaluation |scored |sales )?books\b", text):
            stated = int(match.group(1))
            if books and stated not in (books, tasks) and stated > 20:
                warnings.append("%s says '%s' but the repo has %d evaluation books" % (name, match.group(0), books))
    return sorted(set(warnings))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--results", metavar="PATH", help="a results.json, or the folder submission/results.py wrote")
    parser.add_argument("--suite", metavar="PATH", help="a results.json written by tools/report_suite.py (found by itself when it is in the repo)")
    parser.add_argument("--awaiting", action="store_true", help="reset the results slide to the awaiting state")
    args = parser.parse_args()

    before_hash = {name: digest(name) for name in FILES}
    before = facts()

    build_data.main([])                                          # baselines, replay, story, data.js
    if args.awaiting:
        build_data.sync_results(awaiting=True)
        note = "reset on request"
    else:
        rescored = None if args.results else build_data.repo_text(ingest_findings.RESCORED)
        path, note = (None, "") if rescored else find_results(args.results)
        if rescored:
            done = ingest_findings.ingest(suite=args.suite)
            note = "scores from " + ingest_findings.RESCORED + ", earlier round from " + ingest_findings.REPO_FINDINGS
            if done and done.get("suite"):
                note = "full suite from " + done["suite"]["source"] + " on the scores slide; Round 1 kept: " + note
        elif path:
            build_data.sync_results(source=path)
        elif ingest_findings.newest_findings():
            ingest_findings.ingest()
            note = "no run folders in the repo, so read from " + os.path.relpath(ingest_findings.newest_findings(), ROOT)
        elif not build_data.has_runs(load("results.json")):
            build_data.sync_results(awaiting=True)

    build_data.stamp_assets()                                    # ?v=<hash> on index.html script and css tags
    after = facts()
    changed_files = [name for name in FILES if digest(name) != before_hash[name]]
    print()
    print("results source: %s" % note)
    print("files changed: %s" % (", ".join(changed_files) if changed_files else "none"))
    moved = [key for key in after if after[key] != before.get(key)]
    for key in after:
        if key in moved:
            print("  CHANGED  %s: %s  (was %s)" % (key, after[key], before.get(key)))
        else:
            print("           %s: %s" % (key, after[key]))
    for warning in stale_numbers(load("story.json").get("counts", {})):
        print("warning: " + warning)


if __name__ == "__main__":
    main()
