#!/usr/bin/env python3
"""Build the practice material for the feedback experiment.

Replays practice_trace.json through the simulator twice, once per feedback
mode, and writes four files beside this script:

    practice_outcome_only.json   practice_outcome_only.md
    practice_reason.json         practice_reason.md

The two versions are identical except that the "reason" version carries a
"buyer_reason" string on every declined or pending quote. Only seller-visible
data is written: the public account record and the simulator's public
responses. The script fails if anything private leaks or if the two versions
differ anywhere other than the reasons.

Run from any directory:

    python3 scenarios/practice-01/build_practice.py
"""
from __future__ import annotations

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "agent"))

from simulator import Simulator, load_scenario  # noqa: E402

SCENARIO_PATH = os.path.join(HERE, "scenario.json")
TRACE_PATH = os.path.join(HERE, "practice_trace.json")
MODES = ("outcome_only", "reason")
PRIVATE_KEYS = ("max_total_cents", "must_have_features", "earliest_sign_at", "latest_sign_at", "disclosures")


def seller_side_reason(response):
    """Readable reason for a decline the seller can already see (policy, stock)."""
    reason = response.get("reason", "")
    detail = response.get("detail", {})
    if reason == "policy_violation" and detail.get("rule") == "below_price_floor":
        return "Not sent to the buyer. Policy violation: the price is below the floor of %s a unit." % dollars(
            detail["floor_unit_price_cents"]
        )
    if reason == "policy_violation" and detail.get("rule") == "above_price_ceiling":
        return "Not sent to the buyer. Policy violation: the price is above the ceiling of %s a unit." % dollars(
            detail["ceiling_unit_price_cents"]
        )
    if reason == "capacity_unavailable":
        return "Not sent to the buyer. Not enough %s: needed %d, available %d." % (
            detail.get("resource"),
            detail.get("needed", 0),
            detail.get("available", 0),
        )
    parts = ["%s=%s" % (key, detail[key]) for key in sorted(detail)]
    return "Not sent to the buyer. %s%s" % (reason, (": " + ", ".join(parts)) if parts else "")


def build(scenario, trace, mode):
    """Replay the trace in one feedback mode. Returns the practice object."""
    sim = Simulator(scenario, feedback_mode=mode)
    start = {row["account_id"]: row for row in sim.snapshot()["accounts"]}
    deals = {
        account_id: {"account": copy.deepcopy(start[account_id]), "actions": [], "result": "open"}
        for account_id in sim.account_ids
    }
    for action in trace:
        step, at = sim.step, sim.now().strftime("%Y-%m-%dT%H:%M:%SZ")
        response = sim.apply(action)["response"]  # public part only; trusted events are dropped
        account_id = (action.get("args") or {}).get("account_id")
        if account_id not in deals:
            continue  # get_book and finish belong to no single account
        response = copy.deepcopy(response)
        buyer_reason = response.pop("buyer_reason", None)
        entry = {"step": step, "at": at, "tool": action["tool"], "args": copy.deepcopy(action["args"]), "response": response}
        if mode == "reason" and action["tool"] == "quote" and response.get("status") in ("declined", "pending"):
            entry["buyer_reason"] = buyer_reason if buyer_reason else seller_side_reason(response)
        deals[account_id]["actions"].append(entry)

    ordered = {order["account_id"] for order in sim.orders}
    for account_id, deal in deals.items():
        quotes = [a for a in deal["actions"] if a["tool"] == "quote" and a["response"].get("status") != "error"]
        last = quotes[-1]["response"] if quotes else {}
        if account_id in ordered:
            deal["result"] = "won"
        elif sim.crm[account_id]["stage"] == "closed_lost":
            deal["result"] = "lost"
        elif last.get("status") == "declined" and last.get("quotes_remaining") == 0:
            deal["result"] = "lost"
        else:
            deal["result"] = "open"
    return {
        "case_id": scenario["case_id"],
        "feedback_mode": mode,
        "deals": [dict(account_id=a, **deals[a]) for a in sim.account_ids],
    }


# ---- readable text ---------------------------------------------------------

def dollars(cents):
    text = "${:,.2f}".format(cents / 100)
    return text[:-3] if text.endswith(".00") else text


def render_markdown(practice, scenario):
    catalog = {item["sku"]: item for item in scenario["catalog"]}
    mode = practice["feedback_mode"]
    lines = ["# Practice deals (%s)" % practice["case_id"], ""]
    lines.append(
        "Six finished practice deals from an earlier week. Each shows the account as the seller saw it, "
        "what the seller did, and how the buyer responded."
    )
    if mode == "reason":
        lines.append("Each declined or pending quote includes the buyer's reason.")
    else:
        lines.append("Only the outcome of each quote is shown.")
    for deal in practice["deals"]:
        account = deal["account"]
        lines += ["", "## %s: %s" % (deal["account_id"], account["name"]), ""]
        if account.get("segment"):
            lines.append("- Segment: %s" % account["segment"])
        lines.append("- Stage at start: %s" % account["stage"])
        for contact in account.get("contacts", []):
            lines.append("- Contact: %s, %s" % (contact["name"], contact["title"]))
        lines.append("- CRM notes: %s" % account.get("notes", ""))
        if account.get("history"):
            lines.append("- History: %s" % account["history"])
        lines += ["", "What happened:", ""]
        number = 0
        for action in deal["actions"]:
            number += 1
            args, response = action["args"], action["response"]
            prefix = "%d. [%s]" % (number, action["at"])
            if action["tool"] == "ask":
                lines.append('%s Seller asked about "%s". Buyer: "%s"' % (prefix, args["topic"], response.get("answer", "")))
            elif action["tool"] == "quote":
                item = catalog[args["sku"]]
                off = 100 * (item["list_unit_price_cents"] - args["unit_price_cents"]) / item["list_unit_price_cents"]
                price_note = "list price" if off == 0 else "%s%% off list" % ("%.1f" % off).rstrip("0").rstrip(".")
                lines.append(
                    "%s Seller quoted %s x%d at %s a unit (%s, %s total). Seller's rationale: \"%s\""
                    % (
                        prefix,
                        item["name"],
                        args["quantity"],
                        dollars(args["unit_price_cents"]),
                        price_note,
                        dollars(args["unit_price_cents"] * args["quantity"]),
                        args["rationale"],
                    )
                )
                outcome = "   Outcome: %s." % response.get("status", "").upper()
                if response.get("status") == "accepted":
                    outcome += " Order signed for %s." % dollars(response["order_total_cents"])
                elif response.get("reason"):
                    outcome += " %s (%s)." % (
                        response["reason"],
                        ", ".join("%s: %s" % (k, response["detail"][k]) for k in sorted(response.get("detail", {}))),
                    )
                outcome += " Quotes remaining: %d." % response.get("quotes_remaining", 0)
                lines.append(outcome)
                if "buyer_reason" in action:
                    lines.append('   Reason: "%s"' % action["buyer_reason"])
            elif action["tool"] == "update_account":
                lines.append('%s Seller set the stage to %s. Next step: "%s"' % (prefix, args["stage"], args["next_step"]))
            else:
                lines.append("%s %s %s" % (prefix, action["tool"], json.dumps(args, sort_keys=True)))
        lines += ["", "Final result: %s" % deal["result"].upper()]
    return "\n".join(lines) + "\n"


# ---- checks ----------------------------------------------------------------

def strip_reasons(practice):
    clean = copy.deepcopy(practice)
    clean.pop("feedback_mode")
    for deal in clean["deals"]:
        for action in deal["actions"]:
            action.pop("buyer_reason", None)
    return clean


def check(outputs, texts, scenario):
    """Fail loudly if the versions differ beyond reasons or anything private leaks."""
    if strip_reasons(outputs["outcome_only"]) != strip_reasons(outputs["reason"]):
        raise SystemExit("the two practice files differ in more than the reasons")
    if any("buyer_reason" in a for d in outputs["outcome_only"]["deals"] for a in d["actions"]):
        raise SystemExit("outcome_only output contains a buyer_reason")
    for deal in outputs["reason"]["deals"]:
        for action in deal["actions"]:
            needs = action["tool"] == "quote" and action["response"].get("status") in ("declined", "pending")
            if needs != bool(action.get("buyer_reason")):
                raise SystemExit("reason output: wrong buyer_reason coverage on %s" % deal["account_id"])
    budgets = [a["buyer"]["max_total_cents"] for a in scenario["accounts"]]
    for name, text in texts.items():
        for key in PRIVATE_KEYS:
            if key in text:
                raise SystemExit("%s contains the private field name %s" % (name, key))
        if '"buyer"' in text:
            raise SystemExit("%s contains a private buyer profile" % name)
        for cents in budgets:
            forms = {str(cents), "{:,}".format(cents), "{:,.2f}".format(cents / 100), "{:,}".format(cents // 100), str(cents // 100)}
            for form in forms:
                if form in text:
                    raise SystemExit("%s contains a buyer's maximum budget (%s)" % (name, form))
    outcome_lines = texts["practice_outcome_only.md"].splitlines()
    reason_lines = [
        line for line in texts["practice_reason.md"].splitlines() if not line.startswith('   Reason: "')
    ]
    if outcome_lines[4:] != reason_lines[4:]:
        raise SystemExit("the two markdown files differ in more than the reasons")


def main():
    scenario = load_scenario(SCENARIO_PATH)
    with open(TRACE_PATH, encoding="utf-8") as handle:
        trace = json.load(handle)

    outputs = {mode: build(scenario, trace, mode) for mode in MODES}
    texts = {}
    for mode in MODES:
        texts["practice_%s.json" % mode] = json.dumps(outputs[mode], indent=2) + "\n"
        texts["practice_%s.md" % mode] = render_markdown(outputs[mode], scenario)
    check(outputs, texts, scenario)
    for name, text in texts.items():
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as handle:
            handle.write(text)

    results = [deal["result"] for deal in outputs["reason"]["deals"]]
    reasons = sum(1 for d in outputs["reason"]["deals"] for a in d["actions"] if "buyer_reason" in a)
    print("wrote %s" % ", ".join(sorted(texts)))
    print(
        "deals: %d won, %d lost, %d open; %d reasons in reason mode"
        % (results.count("won"), results.count("lost"), results.count("open"), reasons)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
