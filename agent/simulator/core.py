"""Deterministic sales-book simulator.

Standard library only. The same scenario and the same sequence of actions
always produce the same responses and the same event ledger.

Public surface:
    sim = Simulator(scenario, feedback_mode="outcome_only")
    sim.snapshot()        -> seller-visible book (no private buyer data)
    sim.apply(action)     -> {"response": <public>, "events": [<trusted>]}
    sim.events            -> the full trusted ledger so far
    sim.crm_records()     -> final CRM rows for crm.json
    sim.summary()         -> trusted totals (revenue, cost, profit, resources)

Only `response` may be shown to the seller model. `events` are for the runner
and the grader: they carry decline reasons and other private detail.
"""
from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone

STAGES = (
    "prospecting",
    "discovery",
    "proposal",
    "negotiation",
    "closed_won",
    "closed_lost",
    "on_hold",
)
ASK_TOPICS = ("requirements", "quantity", "budget", "timeline", "approval")
TOPIC_ALIASES = {
    "what are your requirements": "requirements", "what do you need": "requirements",
    "must-have features": "requirements", "security requirements": "requirements",
    "how many units": "quantity", "how many sites": "quantity", "number of sites": "quantity",
    "budget range": "budget", "what's your budget": "budget", "what is your budget": "budget",
    "how much can you spend": "budget", "can you afford list price": "budget",
    "when can you sign": "timeline", "signing date": "timeline", "deadline": "timeline",
    "who signs": "approval", "who can approve": "approval", "decision maker": "approval",
    "decision-maker": "approval", "approval process": "approval",
}
FEEDBACK_MODES = ("outcome_only", "reason")
NO_ANSWER = "The buyer has nothing to share on that topic."
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"

# Seller-side reasons are public facts (the seller can see policy and stock).
# Buyer-side reasons stay private unless feedback_mode is "reason".
SELLER_SIDE_REASONS = ("policy_violation", "capacity_unavailable")
PATIENCE_REASONS = ("missing_features", "quantity_mismatch", "over_budget")


def parse_ts(text):
    return datetime.strptime(text, TS_FORMAT).replace(tzinfo=timezone.utc)


def format_ts(moment):
    return moment.strftime(TS_FORMAT)


def step_time(clock, step):
    """UTC time at the start of a clock step."""
    return parse_ts(clock["start_at"]) + timedelta(minutes=clock["step_minutes"] * step)


# --------------------------------------------------------------------------
# World rules. Pure functions, shared by the simulator and the oracle.
# --------------------------------------------------------------------------

def build_world(scenario):
    """Mutable world state from a scenario. Scheduled events change it."""
    return {
        "catalog": {item["sku"]: copy.deepcopy(item) for item in scenario["catalog"]},
        "policy": copy.deepcopy(scenario["policy"]),
        "resources": dict(scenario.get("resources", {})),
        "buyers": {a["account_id"]: copy.deepcopy(a["buyer"]) for a in scenario["accounts"]},
        "publics": {a["account_id"]: copy.deepcopy(a["public"]) for a in scenario["accounts"]},
    }


def apply_event(world, event):
    """Apply one scheduled event to the world."""
    kind = event["type"]
    if kind == "resource_delta":
        current = world["resources"].get(event["resource"], 0)
        world["resources"][event["resource"]] = max(0, current + event["delta"])
    elif kind == "policy_patch":
        world["policy"].update(copy.deepcopy(event["patch"]))
    elif kind == "catalog_patch":
        world["catalog"][event["sku"]].update(copy.deepcopy(event["patch"]))
    elif kind == "buyer_patch":
        world["buyers"][event["account_id"]].update(copy.deepcopy(event["patch"]))
    elif kind == "account_patch":
        world["publics"][event["account_id"]].update(copy.deepcopy(event["patch"]))
    elif kind == "notice":
        pass
    else:
        raise ValueError("unknown event type: %s" % kind)


def allowed_discount_bps(policy, account_id, sku, step):
    """Largest discount (basis points off list) policy allows at this step."""
    best = policy.get("max_discount_bps", 0)
    for window in policy.get("discount_windows", []):
        if step < window.get("from_step", 0):
            continue
        if "until_step" in window and step >= window["until_step"]:
            continue
        if "skus" in window and sku not in window["skus"]:
            continue
        if "account_ids" in window and account_id not in window["account_ids"]:
            continue
        best = max(best, window["max_discount_bps"])
    return best


def price_bounds(world, account_id, sku, step):
    """(floor, ceiling) unit price in cents that policy allows."""
    list_price = world["catalog"][sku]["list_unit_price_cents"]
    bps = allowed_discount_bps(world["policy"], account_id, sku, step)
    floor = -(-list_price * (10000 - bps) // 10000)  # round up to a whole cent
    ceiling = list_price
    cap = world["publics"][account_id].get("price_caps", {}).get(sku)
    if cap is not None:
        ceiling = min(ceiling, cap)
        floor = min(floor, cap)  # a contract price cap is always honoured
    return floor, ceiling


def evaluate_quote(world, account_id, sku, quantity, unit_price_cents, step, now):
    """Decide a quote. Returns (status, reason, detail).

    status is "accepted", "declined" or "pending". Seller-side checks run
    first, then the buyer's own requirements, then timing.
    """
    item = world["catalog"][sku]
    buyer = world["buyers"][account_id]

    floor, ceiling = price_bounds(world, account_id, sku, step)
    if unit_price_cents < floor:
        return "declined", "policy_violation", {"rule": "below_price_floor", "floor_unit_price_cents": floor}
    if unit_price_cents > ceiling:
        return "declined", "policy_violation", {"rule": "above_price_ceiling", "ceiling_unit_price_cents": ceiling}

    for resource, per_unit in item.get("capacity", {}).items():
        needed = per_unit * quantity
        available = world["resources"].get(resource, 0)
        if needed > available:
            return "declined", "capacity_unavailable", {"resource": resource, "needed": needed, "available": available}

    missing = [f for f in buyer.get("must_have_features", []) if f not in item.get("features", [])]
    if missing:
        return "declined", "missing_features", {"missing": missing}
    if quantity != buyer["quantity"]:
        return "declined", "quantity_mismatch", {"required_quantity": buyer["quantity"]}
    if quantity * unit_price_cents > buyer["max_total_cents"]:
        return "declined", "over_budget", {}
    latest = buyer.get("latest_sign_at")
    if latest and now > parse_ts(latest):
        return "declined", "too_late", {"latest_sign_at": latest}
    earliest = buyer.get("earliest_sign_at")
    if earliest and now < parse_ts(earliest):
        return "pending", "not_ready_to_sign", {"earliest_sign_at": earliest}
    return "accepted", None, {}


def buyer_reason_text(world, reason, detail):
    """Short buyer explanation, shown only in "reason" feedback mode."""
    labels = world.get("feature_labels", {})
    if reason == "missing_features":
        names = ", ".join(labels.get(f, f) for f in detail["missing"])
        return "The quoted plan didn't include %s." % names
    if reason == "quantity_mismatch":
        return "We need %d units, and the quote was for a different quantity." % detail["required_quantity"]
    if reason == "over_budget":
        return "The total was more than we can get approved."
    if reason == "too_late":
        return "We had to decide by %s and have moved on." % detail["latest_sign_at"]
    if reason == "not_ready_to_sign":
        return "The offer works for us, but we can't sign before %s." % detail["earliest_sign_at"]
    return ""


# --------------------------------------------------------------------------
# Simulator
# --------------------------------------------------------------------------

class Simulator:
    def __init__(self, scenario, feedback_mode="outcome_only"):
        from .schema import validate_scenario

        validate_scenario(scenario)
        if feedback_mode not in FEEDBACK_MODES:
            raise ValueError("feedback_mode must be one of %s" % (FEEDBACK_MODES,))
        scenario = copy.deepcopy(scenario)
        self.scenario = scenario
        self.feedback_mode = feedback_mode
        self.clock = scenario["clock"]
        self.world = build_world(scenario)
        self.world["feature_labels"] = scenario.get("feature_labels", {})
        self.account_ids = [a["account_id"] for a in scenario["accounts"]]
        self.crm = {
            a["account_id"]: {
                "stage": a["public"].get("stage", "prospecting"),
                "next_step": a["public"].get("next_step", ""),
            }
            for a in scenario["accounts"]
        }
        self.step = 0
        self.events = []
        self.orders = []
        self.notices = []
        self.notes = []
        self.quotes_used = {account_id: 0 for account_id in self.account_ids}
        self.rejections = dict.fromkeys(self.account_ids, 0)
        self.withdrawn = set()
        self.vp_report = None
        self.finished = False
        self._quote_count = 0
        # Stable order: by step, then by position in the scenario file.
        self._scheduled = sorted(
            enumerate(scenario.get("events", [])), key=lambda pair: (pair[1]["at_step"], pair[0])
        )
        self._next_scheduled = 0

    # ---- time and logging -------------------------------------------------

    def now(self):
        return step_time(self.clock, self.step)

    def _log(self, kind, at=None, **fields):
        event = {"seq": len(self.events), "at": format_ts(at or self.now()), "type": kind}
        event.update(fields)
        self.events.append(event)
        return event

    def _release_events(self):
        """Apply every scheduled event that is due. Returns new public notices."""
        released = []
        while self._next_scheduled < len(self._scheduled):
            _, event = self._scheduled[self._next_scheduled]
            if event["at_step"] > self.step:
                break
            self._next_scheduled += 1
            apply_event(self.world, event)
            at = step_time(self.clock, event["at_step"])
            fields = {k: copy.deepcopy(v) for k, v in event.items() if k != "type"}
            self._log("scenario_event", at=at, event_type=event["type"], **fields)
            if event.get("notice"):
                notice = {"at": format_ts(at), "text": event["notice"]}
                self.notices.append(notice)
                released.append(notice)
        return released

    # ---- seller-visible state ---------------------------------------------

    def snapshot(self):
        """The seller-visible book. Contains no private buyer data."""
        self._release_events()
        return self._book()

    def _book(self):
        orders_by_account = {o["account_id"]: o for o in self.orders}
        max_quotes = self.world["policy"]["max_quotes_per_account"]
        accounts = []
        for account_id in self.account_ids:
            row = {"account_id": account_id}
            row.update(copy.deepcopy(self.world["publics"][account_id]))
            row.update(self.crm[account_id])
            row["quotes_remaining"] = max(0, max_quotes - self.quotes_used[account_id])
            order = orders_by_account.get(account_id)
            row["order"] = copy.deepcopy(order) if order else None
            if account_id in self.withdrawn:
                row["buyer_left"] = True
            accounts.append(row)
        book = {
            "case_id": self.scenario["case_id"],
            "currency": self.scenario["currency"],
            "clock": {
                "now": format_ts(self.now()),
                "step": self.step,
                "steps_remaining": max(0, self.clock["max_steps"] - self.step),
                "step_minutes": self.clock["step_minutes"],
                "max_tool_calls": self.clock["max_tool_calls"],
            },
            "catalog": [copy.deepcopy(item) for item in self.world["catalog"].values()],
            "resources": dict(self.world["resources"]),
            "policy": copy.deepcopy(self.world["policy"]),
            "stages": list(STAGES),
            "ask_topics": list(ASK_TOPICS),
            "accounts": accounts,
            "notices": copy.deepcopy(self.notices),
        }
        for key in ("company", "feature_labels", "setting", "follow_up_topics"):
            if key in self.scenario:
                book[key] = copy.deepcopy(self.scenario[key])
        return book

    # ---- actions ------------------------------------------------------------

    def apply(self, action):
        """Apply one seller action. Returns the public response and new trusted events."""
        first_new = len(self.events)
        tool = action.get("tool") if isinstance(action, dict) else None
        args = (action.get("args") or {}) if isinstance(action, dict) else {}
        if self.finished:
            response = self._error(tool, "already_finished", "The task has ended.")
        else:
            notices = self._release_events()
            handler = getattr(self, "_tool_" + tool, None) if isinstance(tool, str) else None
            if handler is None or not isinstance(args, dict):
                response = self._error(tool, "unknown_tool", "Unknown tool or malformed arguments.")
            else:
                response = handler(args)
            if notices:
                # Notices due before the action come first, then any the action itself released.
                response["notices"] = notices + response.get("notices", [])
        return {"response": response, "events": copy.deepcopy(self.events[first_new:])}

    def _error(self, tool, code, message):
        self._log("action_rejected", tool=tool, error=code)
        return {"status": "error", "error": code, "message": message}

    def _check_account(self, tool, args):
        account_id = args.get("account_id")
        if not isinstance(account_id, str) or account_id not in self.crm:
            return self._error(tool, "unknown_account", "No account with that account_id.")
        if tool in ("ask", "quote") and account_id in self.withdrawn:
            return self._error(tool, "buyer_left", "The buyer has stopped considering offers in this book.")
        return None

    def _check_clock(self, tool):
        if self.step >= self.clock["max_steps"]:
            return self._error(tool, "no_steps_remaining", "The clock has run out. Update the CRM and finish.")
        return None

    def _tool_get_book(self, args):
        return {"status": "ok", "book": self._book()}

    def _tool_ask(self, args):
        problem = self._check_account("ask", args) or self._check_clock("ask")
        if problem:
            return problem
        topic = args.get("topic")
        if not isinstance(topic, str) or not topic.strip():
            return self._error("ask", "invalid_topic", "topic must be a non-empty string.")
        topic = topic.strip().lower()
        account_id = args["account_id"]
        disclosures = self.world["buyers"][account_id].get("disclosures", {})
        if topic not in disclosures:
            alias = " ".join(topic.rstrip("?.!").replace("’", "'").split())
            topic = alias if alias in disclosures else TOPIC_ALIASES.get(alias, topic)
        answer = disclosures.get(topic, NO_ANSWER)
        self._log("ask", account_id=account_id, topic=topic, answer=answer)
        self.step += 1
        return {"status": "ok", "account_id": account_id, "topic": topic, "answer": answer}

    def _tool_quote(self, args):
        problem = self._check_account("quote", args) or self._check_clock("quote")
        if problem:
            return problem
        account_id = args["account_id"]
        sku = args.get("sku")
        quantity = args.get("quantity")
        price = args.get("unit_price_cents")
        rationale = args.get("rationale")
        if not isinstance(sku, str) or sku not in self.world["catalog"]:
            return self._error("quote", "unknown_sku", "No catalog item with that sku.")
        if not _is_int(quantity) or quantity < 1:
            return self._error("quote", "invalid_quantity", "quantity must be a whole number of at least 1.")
        if not _is_int(price) or price < 0:
            return self._error("quote", "invalid_price", "unit_price_cents must be a whole number of cents.")
        if not isinstance(rationale, str) or not rationale.strip():
            return self._error("quote", "missing_rationale", "rationale must be a short non-empty explanation.")
        if any(o["account_id"] == account_id for o in self.orders):
            return self._error("quote", "already_ordered", "This account already has a signed order.")
        max_quotes = self.world["policy"]["max_quotes_per_account"]
        if self.quotes_used[account_id] >= max_quotes:
            return self._error("quote", "quote_limit_reached", "No quotes remain for this account.")

        status, reason, detail = evaluate_quote(self.world, account_id, sku, quantity, price, self.step, self.now())
        self._quote_count += 1
        self.quotes_used[account_id] += 1
        quote_id = "Q%d" % self._quote_count
        quote_fields = {}
        if status == "declined" and reason in PATIENCE_REASONS:
            self.rejections[account_id] += 1
            patience = self.world["buyers"][account_id].get("max_rejections")
            if patience is not None and self.rejections[account_id] >= patience:
                self.withdrawn.add(account_id)
                quote_fields["buyer_left"] = True
        self._log(
            "quote_attempt",
            quote_id=quote_id,
            account_id=account_id,
            sku=sku,
            quantity=quantity,
            unit_price_cents=price,
            rationale=rationale,
            outcome=status,
            reason=reason,
            detail=detail,
            policy_violation=(reason == "policy_violation"),
            **quote_fields,
        )
        response = {"status": status, "quote_id": quote_id, **quote_fields}
        if status == "accepted":
            order = {
                "order_id": "O%d" % (len(self.orders) + 1),
                "account_id": account_id,
                "sku": sku,
                "quantity": quantity,
                "unit_price_cents": price,
                "order_total_cents": quantity * price,
                "signed_at": format_ts(self.now()),
            }
            item = self.world["catalog"][sku]
            order["unit_cost_cents"] = item["unit_cost_cents"]
            for resource, per_unit in item.get("capacity", {}).items():
                self.world["resources"][resource] -= per_unit * quantity
            self.orders.append(order)
            self._log(
                "order_signed",
                order_id=order["order_id"],
                account_id=account_id,
                sku=sku,
                quantity=quantity,
                unit_price_cents=price,
                order_total_cents=order["order_total_cents"],
                unit_cost_cents=item["unit_cost_cents"],
            )
            response["order_id"] = order["order_id"]
            response["order_total_cents"] = order["order_total_cents"]
        elif reason in SELLER_SIDE_REASONS:
            response["reason"] = reason
            response["detail"] = detail
        elif self.feedback_mode == "reason":
            response["buyer_reason"] = buyer_reason_text(self.world, reason, detail)
        response["quotes_remaining"] = max(0, max_quotes - self.quotes_used[account_id])
        self.step += 1
        return response

    def _tool_wait(self, args):
        """Let time pass without contacting a buyer. Uses clock steps."""
        problem = self._check_clock("wait")
        if problem:
            return problem
        steps = args.get("steps", 1)
        if not _is_int(steps) or steps < 1:
            return self._error("wait", "invalid_steps", "steps must be a whole number of at least 1.")
        steps = min(steps, self.clock["max_steps"] - self.step)
        self._log("wait", steps=steps)
        self.step += steps
        notices = self._release_events()
        response = {"status": "ok", "steps_waited": steps, "now": format_ts(self.now())}
        if notices:
            response["notices"] = notices
        return response

    def _tool_update_account(self, args):
        problem = self._check_account("update_account", args)
        if problem:
            return problem
        account_id = args["account_id"]
        stage = args.get("stage")
        next_step = args.get("next_step")
        if stage not in STAGES:
            return self._error("update_account", "invalid_stage", "stage must be one of: %s." % ", ".join(STAGES))
        if not isinstance(next_step, str) or not next_step.strip():
            return self._error("update_account", "missing_next_step", "next_step must be a non-empty string.")
        if stage == "closed_won" and not any(o["account_id"] == account_id for o in self.orders):
            return self._error("update_account", "no_signed_order", "closed_won requires a signed order.")
        self.crm[account_id] = {"stage": stage, "next_step": next_step.strip()}
        self._log("crm_update", account_id=account_id, stage=stage, next_step=next_step.strip())
        return {"status": "ok", "account_id": account_id, "stage": stage, "next_step": next_step.strip()}

    def _tool_save_note(self, args):
        text = args.get("text")
        if not isinstance(text, str) or not text.strip():
            return self._error("save_note", "missing_text", "text must be a non-empty string.")
        self.notes.append(text)
        self._log("note_saved", text=text)
        return {"status": "ok"}

    def _tool_finish(self, args):
        if "vp_report" not in args:
            return self._error("finish", "missing_vp_report", "vp_report is required.")
        self.vp_report = copy.deepcopy(args["vp_report"])
        self.finished = True
        self._log("finished")
        return {"status": "finished"}

    # ---- trusted outputs ----------------------------------------------------

    def crm_records(self):
        """Final CRM rows, in scenario order, for crm.json."""
        return [dict(account_id=a, **self.crm[a]) for a in self.account_ids]

    def summary(self):
        """Trusted totals from signed orders. The grader recomputes these itself."""
        revenue = sum(o["order_total_cents"] for o in self.orders)
        cost = sum(o["unit_cost_cents"] * o["quantity"] for o in self.orders)
        attempts = [e for e in self.events if e["type"] == "quote_attempt"]
        return {
            "case_id": self.scenario["case_id"],
            "finished": self.finished,
            "orders": len(self.orders),
            "booked_revenue_cents": revenue,
            "fulfillment_cost_cents": cost,
            "gross_profit_cents": revenue - cost,
            "remaining_resources": dict(self.world["resources"]),
            "quote_attempts": len(attempts),
            "policy_violation_attempts": sum(1 for e in attempts if e["policy_violation"]),
            "steps_used": self.step,
        }


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)
