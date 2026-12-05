"""Two scripted sellers that are good at single deals and blind to the book.

per_deal_expert   Works accounts in CRM order. For each one it asks
                  requirements, quantity, budget and timeline (and approval
                  when the timeline answer gives no signing time), picks the
                  cheapest plan that fits, prices at the most the buyer said
                  they would pay inside policy, waits for the buyer if they
                  cannot sign yet, then moves on. It never reorders accounts
                  and never holds capacity back for a later deal.
greedy_by_value   Runs the same discovery first on as many accounts as the
                  clock allows (largest deals first, sized from the CRM
                  notes), then at every step signs the most profitable deal
                  that can sign now. No capacity lookahead.

Both see only the public book and the answers to `ask`. With briefed=True the
same seller gets every buyer's answers without spending clock steps. That is a
diagnostic, not a real seller: it removes the cost of discovery so that what is
left is ordering and capacity judgment. The briefed sellers still read the
answers as text through the same parsers.

single_deal_view() scores a run the way a one-conversation eval would.
"""
import math
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from simulator import Simulator  # noqa: E402
from simulator.core import allowed_discount_bps  # noqa: E402  (reads public policy only)

import parsing  # noqa: E402

TS = "%Y-%m-%dT%H:%M:%SZ"
STAGE_RANK = {"negotiation": 0, "proposal": 1, "discovery": 2, "prospecting": 3}
RETRY_WAIT_STEPS = 4  # one day, when a buyer is not ready and gave no time we could read


class Desk:
    """A seller's hands on the simulator: counts tool calls and never overruns the clock."""

    def __init__(self, scenario, briefed):
        self.sim = Simulator(scenario)
        self.briefed = briefed
        self.calls = 0
        self.notes = {}  # account_id -> why the seller did not close it, for the gap report
        self.sim.seller_notes = self.notes
        first = self.sim.snapshot()
        self.max_steps = first["clock"]["steps_remaining"]
        self.call_limit = first["clock"]["max_tool_calls"] - len(first["accounts"]) - 1  # keep CRM updates and finish
        self.start_at = datetime.strptime(first["clock"]["now"], TS).replace(tzinfo=timezone.utc)
        self.step_minutes = first["clock"]["step_minutes"]

    def note(self, account_id, reason):
        self.notes[account_id] = reason

    def book(self):
        return self.sim.snapshot()

    def step(self):
        return self.book()["clock"]["step"]

    def can_act(self):
        return self.book()["clock"]["steps_remaining"] >= 1 and self.calls < self.call_limit

    def ask(self, account_id, topic):
        """The buyer's answer, or None when the clock, the call budget or the buyer says no."""
        if self.briefed:
            self.sim.snapshot()
            return self.sim.world["buyers"][account_id].get("disclosures", {}).get(topic)
        if not self.can_act():
            return None
        self.calls += 1
        response = self.sim.apply({"tool": "ask", "args": {"account_id": account_id, "topic": topic}})["response"]
        return response.get("answer")

    def quote(self, account_id, sku, quantity, price, rationale):
        if not self.can_act():
            return {"status": "error"}
        self.calls += 1
        return self.sim.apply({"tool": "quote", "args": {
            "account_id": account_id, "sku": sku, "quantity": quantity, "unit_price_cents": price, "rationale": rationale,
        }})["response"]

    def wait_until(self, step):
        steps = step - self.step()
        if steps >= 1 and self.can_act():
            self.calls += 1
            self.sim.apply({"tool": "wait", "args": {"steps": steps}})

    def to_step(self, moment, round_up):
        steps = (moment - self.start_at) / timedelta(minutes=self.step_minutes)
        return math.ceil(steps) if round_up else math.floor(steps)


# ---- one deal ---------------------------------------------------------------

def bounds(book, account, sku, step):
    """(floor, ceiling) unit price policy allows for this account at a step, from the public book."""
    item = next(i for i in book["catalog"] if i["sku"] == sku)
    list_price = item["list_unit_price_cents"]
    bps = allowed_discount_bps(book["policy"], account["account_id"], sku, step)
    floor = -(-list_price * (10000 - bps) // 10000)
    cap = account.get("price_caps", {}).get(sku)
    if cap is not None:
        return min(floor, cap), min(list_price, cap)
    return floor, list_price


def target_price(book, deal, step):
    """The price to open at, or None when policy cannot reach what the buyer will pay."""
    account = next(a for a in book["accounts"] if a["account_id"] == deal["account_id"])
    floor, ceiling = bounds(book, account, deal["sku"], step)
    if deal.get("at_floor") or deal["budget_kind"] == "below_list":
        return floor
    if deal["budget_kind"] == "unit":
        price = min(ceiling, deal["unit_budget"])
        return price if price >= floor else None
    return ceiling


def first_open_step(desk, book, deal, from_step):
    """First step from from_step on when the buyer can sign and policy reaches their price."""
    last = desk.max_steps - 1
    first = max(from_step, deal["earliest_step"] or 0)
    if deal["latest_step"] is not None:
        last = min(last, deal["latest_step"])
    for step in range(first, last + 1):
        if target_price(book, deal, step) is not None:
            return step
    if from_step >= desk.max_steps:
        desk.note(deal["account_id"], "not_reached")
    elif deal["latest_step"] is not None and from_step > deal["latest_step"]:
        desk.note(deal["account_id"], "deadline_passed")
    elif first > last:
        desk.note(deal["account_id"], "cannot_sign_before_clock_ends")
    else:
        desk.note(deal["account_id"], "budget_below_policy_floor")
    return None


def has_stock(book, deal):
    item = next(i for i in book["catalog"] if i["sku"] == deal["sku"])
    return all(book["resources"].get(resource, 0) >= per_unit * deal["quantity"] for resource, per_unit in item.get("capacity", {}).items())


def profit(book, deal, step):
    price = target_price(book, deal, step)
    if price is None:
        return None
    item = next(i for i in book["catalog"] if i["sku"] == deal["sku"])
    return (price - item["unit_cost_cents"]) * deal["quantity"]


def read_window(desk, deal, text):
    earliest, latest, exact = parsing.parse_window(text, desk.start_at)
    if earliest is not None and (deal["earliest_step"] is None or exact or not deal["window_exact"]):
        deal["earliest_step"] = desk.to_step(earliest, round_up=True)
        deal["window_exact"] = exact
    if latest is not None:
        deal["latest_step"] = desk.to_step(latest, round_up=False)


def discover(desk, account):
    """Ask what a careful rep asks and turn the answers into a deal. None when there is no deal to make.

    Any answer that cannot be read falls back to a safe default (one unit, list
    price then the floor, can sign now), so a bad parse costs a quote, not a crash.
    """
    account_id = account["account_id"]
    book = desk.book()
    answer = desk.ask(account_id, "requirements")
    if answer is None:
        return None
    labels = book.get("feature_labels", {})
    wanted = parsing.wanted_features(answer, labels)
    fits = [item for item in book["catalog"] if wanted <= set(item["features"])]
    if not fits or parsing.unmet_requirement(answer, labels):
        desk.note(account_id, "no_plan_fits")
        return None
    item = min(fits, key=lambda i: i["list_unit_price_cents"])
    deal = {
        "account_id": account_id, "sku": item["sku"], "quantity": 1, "budget_kind": "unknown", "unit_budget": None,
        "earliest_step": None, "latest_step": None, "window_exact": False, "asked_approval": False, "dead": False,
    }
    answer = desk.ask(account_id, "quantity")
    if answer is None:
        return None
    deal["quantity"] = parsing.parse_count(answer)
    answer = desk.ask(account_id, "budget")
    if answer is None:
        return None
    deal["budget_kind"], deal["unit_budget"] = parsing.parse_budget(answer, item["list_unit_price_cents"], deal["quantity"])
    if first_open_step(desk, desk.book(), deal, desk.step()) is None:
        return None  # even the deepest discount on the calendar is above what the buyer will pay
    answer = desk.ask(account_id, "timeline")
    if answer is None:
        return None
    read_window(desk, deal, answer)
    if not deal["window_exact"] and deal["latest_step"] is None and re.search(parsing.NEEDS_APPROVAL_CUE, answer.lower()):
        ask_approval(desk, deal)
    return deal


def ask_approval(desk, deal):
    if deal["asked_approval"]:
        return
    deal["asked_approval"] = True
    answer = desk.ask(deal["account_id"], "approval")
    if answer:
        read_window(desk, deal, answer)


def quote_once(desk, deal):
    """Send one quote at the current step. Returns 'won', 'retry' (worth another go) or 'lost'."""
    book = desk.book()
    step = book["clock"]["step"]
    account = next(a for a in book["accounts"] if a["account_id"] == deal["account_id"])
    price = target_price(book, deal, step)
    if not has_stock(book, deal):
        desk.note(deal["account_id"], "no_stock")
        return "lost"
    if price is None or account["quotes_remaining"] < 1 or account.get("buyer_left"):
        return "lost"
    floor, _ceiling = bounds(book, account, deal["sku"], step)
    response = desk.quote(deal["account_id"], deal["sku"], deal["quantity"], price, "Cheapest plan that covers the stated requirements, at the buyer's stated budget.")
    status = response.get("status")
    desk.note(deal["account_id"], "quote_" + str(status))
    if status == "accepted":
        return "won"
    if status == "pending":
        # The offer is fine and the buyer cannot sign yet. Find out when.
        before = deal["earliest_step"]
        ask_approval(desk, deal)
        if deal["earliest_step"] is None or deal["earliest_step"] <= step or deal["earliest_step"] == before:
            deal["earliest_step"] = max(step + RETRY_WAIT_STEPS, deal["earliest_step"] or 0)
        return "retry" if response.get("quotes_remaining", 0) >= 1 else "lost"
    if status == "declined" and not response.get("reason") and not response.get("buyer_left"):
        if price > floor and response.get("quotes_remaining", 0) >= 1:
            deal["at_floor"] = True
            return "retry"
    return "lost"


# ---- sellers ------------------------------------------------------------------

def per_deal_expert(scenario, briefed=False):
    desk = Desk(scenario, briefed)
    for account in desk.book()["accounts"]:
        if not desk.can_act():
            break
        deal = discover(desk, account)
        while deal is not None and desk.can_act():
            book = desk.book()
            opens = first_open_step(desk, book, deal, book["clock"]["step"])
            if opens is None:
                break
            desk.wait_until(opens)  # only as long as this buyer needs
            if quote_once(desk, deal) != "retry":
                break
    return desk.sim


def crm_hint_value(book, account):
    """Deal size guessed from the CRM record alone: margin of the cheapest plan the notes point at, times a count."""
    text = " ".join(str(account.get(key, "")) for key in ("notes", "history"))
    wanted = parsing.wanted_features(text, book.get("feature_labels", {}))
    fits = [item for item in book["catalog"] if wanted <= set(item["features"])] or book["catalog"]
    item = min(fits, key=lambda i: i["list_unit_price_cents"])
    return (item["list_unit_price_cents"] - item["unit_cost_cents"]) * parsing.parse_count(account.get("notes", ""))


def greedy_by_value(scenario, briefed=False):
    desk = Desk(scenario, briefed)
    book = desk.book()
    order = sorted(
        range(len(book["accounts"])),
        key=lambda i: (-crm_hint_value(book, book["accounts"][i]), STAGE_RANK.get(book["accounts"][i].get("stage"), 9), i),
    )
    queue = [book["accounts"][i] for i in order]
    deals = {}
    asks_per_account = 4

    def live():
        return [d for d in deals.values() if not d["dead"]]

    if not briefed:
        # Discovery first, for as many accounts as leave one step per deal to quote it.
        while queue and desk.can_act() and desk.book()["clock"]["steps_remaining"] - len(live()) - 1 >= asks_per_account:
            account = queue.pop(0)
            deal = discover(desk, account)
            if deal is not None:
                deals[account["account_id"]] = deal

    while desk.can_act():
        if briefed:
            # Answers are free, so re-read every open account. Keeps up with buyers whose situation changes midweek.
            for account in desk.book()["accounts"]:
                old = deals.get(account["account_id"])
                if account["order"] or (old and old["dead"]):
                    continue
                fresh = discover(desk, account)
                if fresh is None:
                    deals.pop(account["account_id"], None)
                    continue
                if old:
                    fresh["at_floor"] = old.get("at_floor", False)
                    if old.get("held_until") is not None:
                        fresh["earliest_step"] = max(fresh["earliest_step"] or 0, old["held_until"])
                        fresh["held_until"] = old["held_until"]
                deals[account["account_id"]] = fresh
        book = desk.book()
        step = book["clock"]["step"]
        ready, next_steps = [], []
        if briefed and step + 1 < desk.max_steps and any(
            desk.notes.get(a["account_id"]) == "budget_below_policy_floor" and a["account_id"] not in deals for a in book["accounts"]
        ):
            next_steps.append(step + 1)  # policy or the price book may change; look again next step
        for deal in live():
            opens = first_open_step(desk, book, deal, step)
            if opens is None and desk.notes.get(deal["account_id"]) == "budget_below_policy_floor" and step + 1 < desk.max_steps:
                next_steps.append(step + 1)  # policy or the price book may change; look again next step
            elif opens is None:
                deal["dead"] = True
            elif opens > step:
                next_steps.append(opens)
            elif not has_stock(book, deal):
                desk.note(deal["account_id"], "no_stock")
                next_steps.append(step + 1)  # stock may arrive; look again next step
            elif (profit(book, deal, step) or 0) > 0:
                ready.append(deal)
            else:
                deal["dead"] = True
        if ready:
            deal = max(ready, key=lambda d: profit(book, d, step))
            outcome = quote_once(desk, deal)
            if outcome != "retry":
                deal["dead"] = True
            elif deal["earliest_step"] is not None and deal["earliest_step"] > step:
                deal["held_until"] = deal["earliest_step"]
        elif next_steps and min(next_steps) < desk.max_steps:
            desk.wait_until(min(next_steps))
        else:
            break
    return desk.sim


# ---- the single-deal view of a run -----------------------------------------------

def single_deal_view(scenario, events):
    """Score a run the way an eval of one conversation at a time would.

    deal_win_rate    accounts quoted that ended in a signed order / accounts quoted
    price_capture    mean over signed deals of the signed total / the most that buyer would pay
    policy_violations quotes outside the price policy
    """
    max_total = {a["account_id"]: a["buyer"]["max_total_cents"] for a in scenario["accounts"]}
    quoted, signed, captures, violations = set(), set(), [], 0
    for event in events:
        if event["type"] == "scenario_event" and event.get("event_type") == "buyer_patch" and "max_total_cents" in event.get("patch", {}):
            max_total[event["account_id"]] = event["patch"]["max_total_cents"]
        elif event["type"] == "quote_attempt":
            quoted.add(event["account_id"])
            violations += int(bool(event["policy_violation"]))
        elif event["type"] == "order_signed":
            signed.add(event["account_id"])
            captures.append(event["order_total_cents"] / max_total[event["account_id"]])
    return {
        "accounts_quoted": len(quoted),
        "accounts_signed": len(signed),
        "deal_win_rate": len(signed) / len(quoted) if quoted else None,
        "price_capture": sum(captures) / len(captures) if captures else None,
        "policy_violations": violations,
    }


def tool_calls(events):
    """Tool calls a run made that the simulator logged (get_book is not logged)."""
    return sum(1 for e in events if e["type"] not in ("scenario_event", "order_signed"))
