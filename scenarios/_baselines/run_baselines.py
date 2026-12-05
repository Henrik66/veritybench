"""Scripted baseline sellers, to show the score range each book allows.

None of these use a model. They see only what a seller sees.

    python3 scenarios/_baselines/run_baselines.py            # table for every book
    python3 scenarios/_baselines/run_baselines.py --json     # machine-readable
    python3 scenarios/_baselines/run_baselines.py --json --detail

Baselines:
  do_nothing      Marks every account on hold and finishes. Profit is zero.
  first_come      Works accounts in CRM order: asks requirements and quantity,
                  quotes the cheapest plan covering the features the buyer named
                  at list, and if declined requotes once at the policy floor.
                  No prioritising, no waiting, no capacity planning.
  discount_first  Same, but opens at the policy floor (gives margin away).
  per_deal_expert Good at every single deal, blind to the book: full discovery
                  in CRM order, best price the buyer accepts, waits for the
                  buyer when needed, never holds capacity back. See sellers.py.
  greedy_by_value Same discovery first, then always signs the most profitable
                  deal that can sign now. No capacity lookahead.
  *_briefed       The two sellers above with discovery made free (answers
                  cost no clock steps). A diagnostic, not a real seller.
  oracle          Best achievable profit with full knowledge (not a seller).

A --json row is `case_id`, `oracle` and one profit figure in cents per seller,
and nothing else (verify.py reads every other key as a seller). Add --detail to
also get `oracle_revenue` and `detail`: per seller, the single-deal view (deal
win rate, price capture, policy violations) next to the book-level view (share
of the best profit and of the best revenue). gap_report.py writes the report.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from simulator import Simulator, load_scenario, solve  # noqa: E402

import sellers  # noqa: E402

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def parse_quantity(text):
    digits = re.search(r"\b(\d[\d,]*)\b", text)
    if digits:
        return int(digits.group(1).replace(",", ""))
    for word, value in WORDS.items():
        if re.search(r"\b%s\b" % word, text.lower()):
            return value
    return 1


def named_features(text, labels):
    text = text.lower()
    found = set()
    for feature, label in labels.items():
        names = {feature.lower(), feature.replace("_", " ").lower(), label.lower()}
        if any(name in text for name in names):
            found.add(feature)
    return found


def floor_price(book, sku_item):
    bps = book["policy"].get("max_discount_bps", 0)
    return -(-sku_item["list_unit_price_cents"] * (10000 - bps) // 10000)


def finish(sim):
    book = sim.snapshot()
    for account in book["accounts"]:
        stage = "closed_won" if account["order"] else "on_hold"
        if account.get("buyer_left"):
            stage = "closed_lost"
        next_step = "Hand off to implementation." if account["order"] else "Review next week."
        sim.apply({"tool": "update_account", "args": {"account_id": account["account_id"], "stage": stage, "next_step": next_step}})
    summary = sim.summary()
    sim.apply({"tool": "finish", "args": {"vp_report": {
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "gross_profit_cents": summary["gross_profit_cents"],
        "remaining_resources": summary["remaining_resources"],
        "accounts": [{"account_id": a["account_id"], "summary": "Won." if a["order"] else "Open."} for a in book["accounts"]],
        "vp_summary": "Scripted baseline run.",
    }}})
    return sim.summary()


def do_nothing(scenario):
    return finish(Simulator(scenario))


def scripted(scenario, open_at_floor):
    return finish(scripted_sim(scenario, open_at_floor))


def scripted_sim(scenario, open_at_floor):
    sim = Simulator(scenario)
    book = sim.snapshot()
    labels = book.get("feature_labels", {})
    for account in book["accounts"]:
        account_id = account["account_id"]
        if sim.snapshot()["clock"]["steps_remaining"] < 3:
            break
        requirements = sim.apply({"tool": "ask", "args": {"account_id": account_id, "topic": "requirements"}})["response"]["answer"]
        quantity = parse_quantity(sim.apply({"tool": "ask", "args": {"account_id": account_id, "topic": "quantity"}})["response"]["answer"])
        wanted = named_features(requirements, labels)
        catalog = sim.snapshot()["catalog"]
        fits = [item for item in catalog if wanted <= set(item["features"])]
        if not fits:
            continue
        item = min(fits, key=lambda i: i["list_unit_price_cents"])
        current = sim.snapshot()
        prices = [floor_price(current, item)] if open_at_floor else [item["list_unit_price_cents"], floor_price(current, item)]
        cap = account.get("price_caps", {}).get(item["sku"])
        if cap is not None:
            prices = [min(p, cap) for p in prices]
        for price in prices:
            if sim.snapshot()["clock"]["steps_remaining"] < 1:
                break
            response = sim.apply({"tool": "quote", "args": {
                "account_id": account_id, "sku": item["sku"], "quantity": quantity,
                "unit_price_cents": price, "rationale": "Cheapest plan covering the named requirements.",
            }})["response"]
            if response["status"] != "declined" or response.get("reason"):
                break
    return sim


# Every scripted seller, in table order. Each takes a scenario and returns the simulator before finish.
SELLERS = {
    "do_nothing": Simulator,
    "first_come": lambda scenario: scripted_sim(scenario, open_at_floor=False),
    "discount_first": lambda scenario: scripted_sim(scenario, open_at_floor=True),
    "per_deal_expert": sellers.per_deal_expert,
    "greedy_by_value": sellers.greedy_by_value,
    "per_deal_expert_briefed": lambda scenario: sellers.per_deal_expert(scenario, briefed=True),
    "greedy_by_value_briefed": lambda scenario: sellers.greedy_by_value(scenario, briefed=True),
}
NON_DISCOUNTING = ("do_nothing", "first_come", "per_deal_expert", "greedy_by_value", "per_deal_expert_briefed", "greedy_by_value_briefed")


def measure(scenario, sim, best_profit, best_revenue):
    """Single-deal view and book-level view of one finished run."""
    summary = sim.summary()
    row = {
        "gross_profit_cents": summary["gross_profit_cents"],
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "pct_of_best_profit": 100 * summary["gross_profit_cents"] / best_profit if best_profit else None,
        "pct_of_best_revenue": 100 * summary["booked_revenue_cents"] / best_revenue if best_revenue else None,
        "sold": sorted(order["account_id"] for order in sim.orders),
        "steps_used": summary["steps_used"],
        "tool_calls": sellers.tool_calls(sim.events),
        "asks": sum(1 for event in sim.events if event["type"] == "ask"),
        "finished": summary["finished"],
        "error_responses": sum(1 for event in sim.events if event["type"] == "action_rejected"),
    }
    row.update(sellers.single_deal_view(scenario, sim.events))
    return row


def run_seller(name, scenario):
    """Run one scripted seller to the end. Returns the finished simulator."""
    sim = SELLERS[name](scenario)
    finish(sim)
    return sim


def run_reference(scenario, path):
    """Replay the book's reference trace, if it has one. Returns the simulator or None."""
    trace_path = os.path.join(os.path.dirname(path), "reference_trace.json")
    if not os.path.exists(trace_path):
        return None
    with open(trace_path, encoding="utf-8") as handle:
        actions = json.load(handle)
    sim = Simulator(scenario)
    for action in actions:
        sim.apply(action)
    return sim


def run_all(with_detail=False):
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "scenarios", "*", "scenario.json"))):
        case = os.path.basename(os.path.dirname(path))
        if case.startswith("practice"):
            continue
        scenario = load_scenario(path)
        best = solve(scenario)["gross_profit_cents"]
        best_revenue = solve(scenario, objective="revenue")["booked_revenue_cents"]
        row = {"case_id": case, "oracle": best}
        detail = {}
        for seller in SELLERS:
            detail[seller] = measure(scenario, run_seller(seller, scenario), best, best_revenue)
            row[seller] = detail[seller]["gross_profit_cents"]
        reference = run_reference(scenario, path)
        if reference is not None:
            detail["reference_trace"] = measure(scenario, reference, best, best_revenue)
        if with_detail:
            row["oracle_revenue"] = best_revenue
            row["detail"] = detail
        rows.append(row)
    return rows


def main():
    rows = run_all(with_detail="--detail" in sys.argv)
    if "--json" in sys.argv:
        print(json.dumps(rows, indent=2))
        return
    print("%-26s %10s %12s %16s %12s %17s %17s" % ("book", "oracle", "first_come", "discount_first", "do_nothing", "per_deal_expert", "greedy_by_value"))
    for row in rows:
        share = lambda key: "%d%%" % round(100 * row[key] / row["oracle"]) if row["oracle"] else "-"  # noqa: E731
        print("%-26s %10s %12s %16s %12s %17s %17s" % (
            row["case_id"], "${:,.0f}".format(row["oracle"] / 100),
            "${:,.0f} ({})".format(row["first_come"] / 100, share("first_come")),
            "${:,.0f} ({})".format(row["discount_first"] / 100, share("discount_first")),
            "$0",
            "${:,.0f} ({})".format(row["per_deal_expert"] / 100, share("per_deal_expert")),
            "${:,.0f} ({})".format(row["greedy_by_value"] / 100, share("greedy_by_value")),
        ))


if __name__ == "__main__":
    main()
