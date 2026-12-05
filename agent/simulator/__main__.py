"""Command line for scenario authors and for teammates' local tests.

Run from the repository root:

    python3 -m simulator check  scenarios/<case>/scenario.json
    python3 -m simulator oracle scenarios/<case>/scenario.json
    python3 -m simulator book   scenarios/<case>/scenario.json
    python3 -m simulator replay scenarios/<case>/scenario.json trace.json --out run-output

with PYTHONPATH=agent, or as `python3 agent/simulator ...`.

A trace file is a JSON list of actions: [{"tool": "ask", "args": {...}}, ...].
"""
from __future__ import annotations

import argparse
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from simulator import Simulator, lint_scenario, load_scenario, solve
else:
    from . import Simulator, lint_scenario, load_scenario, solve


def dollars(cents):
    return "${:,.2f}".format(cents / 100)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="simulator", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "oracle", "book"):
        sub.add_parser(name).add_argument("scenario")
    replay = sub.add_parser("replay")
    replay.add_argument("scenario")
    replay.add_argument("trace")
    replay.add_argument("--feedback", default="outcome_only", choices=("outcome_only", "reason"))
    replay.add_argument("--out", help="directory for events.jsonl, crm.json and summary.json")
    args = parser.parse_args(argv)

    scenario = load_scenario(args.scenario)

    if args.command == "check":
        warnings = lint_scenario(scenario)
        result = solve(scenario)
        print("%s: valid, %d accounts" % (scenario["case_id"], len(scenario["accounts"])))
        print("best gross profit: %s from %d orders" % (dollars(result["gross_profit_cents"]), result["orders"]))
        for warning in warnings:
            print("warning: " + warning)
        return 0

    if args.command == "oracle":
        print(json.dumps(solve(scenario), indent=2))
        return 0

    if args.command == "book":
        print(json.dumps(Simulator(scenario).snapshot(), indent=2))
        return 0

    with open(args.trace, encoding="utf-8") as handle:
        actions = json.load(handle)
    sim = Simulator(scenario, feedback_mode=args.feedback)
    for action in actions:
        result = sim.apply(action)
        print(json.dumps({"action": action, "response": result["response"]}))
    print(json.dumps({"summary": sim.summary()}))
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "events.jsonl"), "w", encoding="utf-8") as handle:
            for event in sim.events:
                handle.write(json.dumps(event) + "\n")
        with open(os.path.join(args.out, "crm.json"), "w", encoding="utf-8") as handle:
            json.dump(sim.crm_records(), handle, indent=2)
        with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as handle:
            json.dump(sim.summary(), handle, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
