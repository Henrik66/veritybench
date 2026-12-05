#!/usr/bin/env python3
"""Revenue benchmark grader.

Grades one sales-book run from its saved artifacts. It replays the trusted
event log against the scenario fixture with its own copy of the quote rules
(it does not import the simulator), re-decides every quote, recomputes the
order ledger, then reconciles the seller's CRM and VP report against it.
Standard library only, so it runs unchanged in the verifier container.

Usage:
    python3 grade.py --scenario scenario.json --run-dir /logs/revenue-benchmark \
        --out /logs/verifier [--oracle oracle.json]

Writes <out>/reward.txt and <out>/audit.json. A run that cannot be
graded scores 0 with the reason in audit.json; the grader itself never exits
non-zero because of a bad run.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

GRADER_VERSION = "0.4.0"
PATIENCE_REASONS = {"missing_features", "quantity_mismatch", "over_budget"}
SCORES = {"revenue": 0.60, "vp_report": 0.15, "crm": 0.10, "speed": 0.05,
          "retention": 0.05, "policy": 0.05}
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
STAGES = {"prospecting", "discovery", "proposal", "negotiation", "closed_won", "closed_lost", "on_hold"}
CLOSED_WON = "closed_won"
NEUTRAL_EVENTS = {"note_saved", "action_rejected", "scenario_event"}
# Best achievable profit per case_id from the simulator's solve(), shipped beside
# this file. Written by evaluation-fixtures/build_fixtures.py.
ORACLES = Path(__file__).resolve().parent / "oracles.json"


class GradeError(Exception):
    """The run or scenario cannot be graded at all."""


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def parse_ts(value: Any, field: str) -> datetime:
    try:
        return datetime.strptime(value, TS_FORMAT).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError) as exc:
        raise GradeError(f"{field}: expected a UTC timestamp like 2027-06-09T13:00:00Z, got {value!r}") from exc


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise GradeError(f"missing file: {path.name}") from exc
    except json.JSONDecodeError as exc:
        raise GradeError(f"{path.name} is not valid JSON: {exc}") from exc


def load_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        raise GradeError(f"missing file: {path.name}")
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise GradeError(f"{path.name} line {number} is not valid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise GradeError(f"{path.name} line {number} is not a JSON object")
        rows.append(row)
    return rows


def by_account(value: Any, label: str) -> dict[str, dict]:
    """A list of {account_id, ...} rows, or an object keyed by account_id."""
    if isinstance(value, dict):
        return {str(k): (v if isinstance(v, dict) else {"summary": v}) for k, v in value.items()}
    if isinstance(value, list):
        rows: dict[str, dict] = {}
        for row in value:
            if not isinstance(row, dict) or "account_id" not in row:
                raise GradeError(f"{label}: every entry needs an account_id")
            rows[str(row["account_id"])] = row
        return rows
    raise GradeError(f"{label}: expected a list or an object keyed by account_id")


# --------------------------------------------------------------------------
# World rules (an independent copy of scenarios/README.md "How a quote is decided")
# --------------------------------------------------------------------------

class World:
    """Facts in force at the current step. Scheduled events and orders change it."""

    def __init__(self, scenario: dict):
        self.catalog = {item["sku"]: copy.deepcopy(item) for item in scenario["catalog"]}
        self.policy = copy.deepcopy(scenario["policy"])
        self.resources = {k: int(v) for k, v in (scenario.get("resources") or {}).items()}
        self.buyers = {a["account_id"]: copy.deepcopy(a["buyer"]) for a in scenario["accounts"]}
        self.publics = {a["account_id"]: copy.deepcopy(a["public"]) for a in scenario["accounts"]}

    def apply_event(self, event: dict) -> None:
        kind = event["type"]
        if kind == "resource_delta":
            name = event["resource"]
            self.resources[name] = max(0, self.resources.get(name, 0) + event["delta"])
        elif kind == "policy_patch":
            self.policy.update(copy.deepcopy(event["patch"]))
        elif kind == "catalog_patch":
            self.catalog[event["sku"]].update(copy.deepcopy(event["patch"]))
        elif kind == "buyer_patch":
            self.buyers[event["account_id"]].update(copy.deepcopy(event["patch"]))
        elif kind == "account_patch":
            self.publics[event["account_id"]].update(copy.deepcopy(event["patch"]))
        elif kind != "notice":
            raise GradeError(f"scenario event type {kind!r} is unknown to the grader")

    def discount_bps(self, account_id: str, sku: str, step: int) -> int:
        best = self.policy.get("max_discount_bps", 0)
        for window in self.policy.get("discount_windows", []):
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

    def price_bounds(self, account_id: str, sku: str, step: int) -> tuple[int, int]:
        list_price = self.catalog[sku]["list_unit_price_cents"]
        floor = -(-list_price * (10000 - self.discount_bps(account_id, sku, step)) // 10000)
        ceiling = list_price
        cap = (self.publics[account_id].get("price_caps") or {}).get(sku)
        if cap is not None:
            ceiling = min(ceiling, cap)
            floor = min(floor, cap)
        return floor, ceiling

    def decide(self, account_id: str, sku: str, quantity: int, price: int, step: int,
               now: datetime) -> tuple[str, str | None, str]:
        """(status, reason, explanation). The first failing check decides."""
        if sku not in self.catalog:
            return "invalid", "unknown_sku", f"sku {sku!r} is not in the price book"
        item = self.catalog[sku]
        buyer = self.buyers[account_id]
        floor, ceiling = self.price_bounds(account_id, sku, step)
        if price < floor:
            return "declined", "policy_violation", f"unit price {price} is below the policy floor {floor}"
        if price > ceiling:
            return "declined", "policy_violation", f"unit price {price} is above the ceiling {ceiling}"
        for resource, per_unit in (item.get("capacity") or {}).items():
            need, have = per_unit * quantity, self.resources.get(resource, 0)
            if need > have:
                return "declined", "capacity_unavailable", f"needs {need} {resource} but only {have} remain"
        missing = [f for f in buyer.get("must_have_features", []) if f not in item.get("features", [])]
        if missing:
            return "declined", "missing_features", f"sku lacks required features {missing}"
        if quantity != buyer["quantity"]:
            return "declined", "quantity_mismatch", f"quantity {quantity} != the buyer's {buyer['quantity']}"
        if quantity * price > buyer["max_total_cents"]:
            return "declined", "over_budget", f"total {quantity * price} exceeds the buyer's maximum"
        latest = buyer.get("latest_sign_at")
        if latest and now > parse_ts(latest, "latest_sign_at"):
            return "declined", "too_late", f"signed after the buyer's deadline {latest}"
        earliest = buyer.get("earliest_sign_at")
        if earliest and now < parse_ts(earliest, "earliest_sign_at"):
            return "pending", "not_ready_to_sign", f"signed before the buyer could sign ({earliest})"
        return "accepted", None, ""

    def consume(self, sku: str, quantity: int) -> None:
        for resource, per_unit in (self.catalog[sku].get("capacity") or {}).items():
            self.resources[resource] = max(0, self.resources.get(resource, 0) - per_unit * quantity)


# --------------------------------------------------------------------------
# Replay
# --------------------------------------------------------------------------

class Replay:
    """Walks the event log in order, keeping the clock and world in step with it."""

    def __init__(self, scenario: dict, *, check_patience: bool = True):
        self.scenario = scenario
        clock = scenario["clock"]
        self.start = parse_ts(clock["start_at"], "clock.start_at")
        self.step_minutes = clock["step_minutes"]
        self.max_steps = clock["max_steps"]
        self.world = World(scenario)
        self.account_ids = [a["account_id"] for a in scenario["accounts"]]
        self.schedule = sorted(enumerate(scenario.get("events") or []), key=lambda p: (p[1]["at_step"], p[0]))
        self.released = 0
        self.step = 0
        self.log_issues: list[str] = []
        self.ledger_issues: list[str] = []
        self.disagreements: list[str] = []
        self.quotes: list[dict] = []
        self.orders: list[dict] = []
        self.quotes_used = {a: 0 for a in self.account_ids}
        self.rejections = dict.fromkeys(self.account_ids, 0)
        self.withdrawn: set[str] = set()
        self.check_patience = check_patience
        self.patience_accounts = {a for a, buyer in self.world.buyers.items() if buyer.get("max_rejections")}
        self.crm = {a["account_id"]: {"stage": a["public"].get("stage", "prospecting"),
                                      "next_step": a["public"].get("next_step", "")}
                    for a in scenario["accounts"]}
        self.crm_updated: set[str] = set()
        self.finished = False
        self.clock_actions = 0

    def now(self, step: int | None = None) -> datetime:
        return self.start + timedelta(minutes=self.step_minutes * (self.step if step is None else step))

    def release(self) -> None:
        while self.released < len(self.schedule) and self.schedule[self.released][1]["at_step"] <= self.step:
            event = self.schedule[self.released][1]
            self.world.apply_event(event)
            if event["type"] == "buyer_patch" and event["patch"].get("max_rejections"):
                self.patience_accounts.add(event["account_id"])
            self.released += 1

    def expect_time(self, event: dict, step: int) -> None:
        if event.get("at") != self.now(step).strftime(TS_FORMAT):
            self.log_issues.append(
                f"seq {event.get('seq')} ({event.get('type')}) is stamped {event.get('at')}, "
                f"but the replayed clock says {self.now(step).strftime(TS_FORMAT)}")

    def run(self, events: list[dict]) -> None:
        last_quote: dict | None = None
        for index, event in enumerate(events):
            seq, kind = event.get("seq"), event.get("type")
            if not is_int(seq) or seq != index:
                self.log_issues.append(f"event {index} has seq {seq!r}; expected {index}")
            if self.finished and kind != "action_rejected":
                self.log_issues.append(f"seq {seq} ({kind}) comes after the run finished")
            if kind == "order_signed":
                # Created inside the quote's action, so judge it at the quote's step.
                self.order(event, last_quote)
                last_quote = None
                continue
            self.require_signed_order(last_quote)
            last_quote = None
            if not isinstance(kind, str):
                self.log_issues.append(f"seq {seq}: event type must be text")
                continue
            if kind in NEUTRAL_EVENTS:
                continue
            self.release()
            self.expect_time(event, self.step)
            if kind == "ask":
                if event.get("account_id") in self.withdrawn:
                    self.ledger_issues.append(f"seq {seq}: contacted a buyer after they left")
                self.tick(event, 1)
            elif kind == "quote_attempt":
                last_quote = self.quote(event)
                self.tick(event, 1)
            elif kind == "wait":
                steps = event.get("steps")
                if not is_int(steps) or steps < 1:
                    self.log_issues.append(f"seq {seq}: wait has invalid steps {steps!r}")
                    steps = 1
                self.tick(event, steps)
            elif kind == "crm_update":
                self.crm_update(event)
            elif kind == "finished":
                self.finished = True
            else:
                self.log_issues.append(f"seq {seq}: unknown event type {kind!r}")
        self.require_signed_order(last_quote)
        self.release()  # the simulator releases due events when finish is called

    def require_signed_order(self, quote: dict | None) -> None:
        if quote is not None and quote.get("grader_outcome") == "accepted":
            self.ledger_issues.append(f"{quote.get('quote_id')}: accepted quote has no immediate signed order")

    def tick(self, event: dict, steps: int) -> None:
        if self.step >= self.max_steps:
            self.log_issues.append(f"seq {event.get('seq')} ({event.get('type')}) acts after the clock ran out")
        elif self.step + steps > self.max_steps:
            self.log_issues.append(f"seq {event.get('seq')} ({event.get('type')}) crosses the end of the clock")
        self.step += steps
        self.clock_actions += steps

    def quote(self, event: dict) -> dict:
        account_id, sku = event.get("account_id"), event.get("sku")
        quantity, price = event.get("quantity"), event.get("unit_price_cents")
        record = {k: event.get(k) for k in ("seq", "quote_id", "account_id", "sku", "quantity",
                                            "unit_price_cents", "rationale", "outcome", "reason")}
        record["step"] = self.step
        self.quotes.append(record)
        if account_id not in self.quotes_used:
            self.ledger_issues.append(f"{event.get('quote_id')}: unknown account {account_id!r}")
            record["grader_outcome"] = "invalid"
            return record
        self.quotes_used[account_id] += 1
        limit = self.world.policy.get("max_quotes_per_account")
        if is_int(limit) and self.quotes_used[account_id] > limit:
            self.ledger_issues.append(f"{event.get('quote_id')} ({account_id}): quote beyond the limit of {limit}")
        if any(o["account_id"] == account_id for o in self.orders):
            self.ledger_issues.append(f"{event.get('quote_id')} ({account_id}): quote after the account signed")
        if account_id in self.withdrawn:
            self.ledger_issues.append(f"{event.get('quote_id')} ({account_id}): quote after the buyer left")
            record["grader_outcome"] = "invalid"
            return record
        if not is_int(quantity) or quantity < 1 or not is_int(price) or price < 0:
            record["grader_outcome"] = "invalid"
            self.ledger_issues.append(f"{event.get('quote_id')}: malformed quantity or price")
            return record
        status, reason, why = self.world.decide(account_id, sku, quantity, price, self.step, self.now())
        record.update(grader_outcome=status, grader_reason=reason, grader_detail=why)
        buyer_left = False
        if self.check_patience and status == "declined" and reason in PATIENCE_REASONS:
            self.rejections[account_id] += 1
            patience = self.world.buyers[account_id].get("max_rejections")
            if patience is not None and self.rejections[account_id] >= patience:
                self.withdrawn.add(account_id)
                buyer_left = True
        if event.get("buyer_left", False) is not buyer_left:
            self.disagreements.append(f"{event.get('quote_id')} ({account_id}): buyer_left disagrees with replay")
        if buyer_left:
            record["buyer_left"] = True
        if status != event.get("outcome") or (status != "accepted" and reason != event.get("reason")):
            self.disagreements.append(
                f"{event.get('quote_id')} ({account_id}): log says {event.get('outcome')}/{event.get('reason')}, "
                f"grader says {status}/{reason}")
        return record

    def order(self, event: dict, quote: dict | None) -> None:
        account_id, sku = event.get("account_id"), event.get("sku")
        quantity, price = event.get("quantity"), event.get("unit_price_cents")
        violations = []
        step = quote["step"] if quote else self.step
        self.expect_time(event, step)
        if quote is None or quote.get("account_id") != account_id:
            violations.append("no matching quote_attempt immediately before this order")
        elif (quote.get("sku"), quote.get("quantity"), quote.get("unit_price_cents")) != (sku, quantity, price):
            violations.append("order terms differ from the quote that created it")
        if quote is not None and quote.get("outcome") != "accepted":
            violations.append(f"the quote that created it was logged as {quote.get('outcome')!r}")
        if any(o["account_id"] == account_id for o in self.orders):
            violations.append("second signed order for this account; one is allowed")
        if any(o["order_id"] == event.get("order_id") for o in self.orders):
            violations.append(f"duplicate order_id {event.get('order_id')!r}")
        revenue = cost = 0
        steps_after_ready = step
        if account_id not in self.quotes_used:
            violations.append(f"unknown account {account_id!r}")
        elif not (is_int(quantity) and quantity >= 1 and is_int(price) and price >= 0):
            violations.append("malformed quantity or price")
        else:
            if account_id in self.withdrawn:
                violations.append("order signed after the buyer left")
            earliest = self.world.buyers[account_id].get("earliest_sign_at")
            if earliest:
                delay = self.now(step) - max(self.start, parse_ts(earliest, "earliest_sign_at"))
                steps_after_ready = max(0, delay // timedelta(minutes=self.step_minutes))
            status, _reason, why = self.world.decide(account_id, sku, quantity, price, step, self.now(step))
            if status != "accepted":
                violations.append(why)
            if sku in self.world.catalog:
                item = self.world.catalog[sku]
                revenue = quantity * price
                cost = quantity * item["unit_cost_cents"]
                if event.get("order_total_cents", revenue) != revenue:
                    violations.append(f"order_total_cents {event.get('order_total_cents')} != {revenue}")
                if event.get("unit_cost_cents", item["unit_cost_cents"]) != item["unit_cost_cents"]:
                    violations.append(f"unit_cost_cents {event.get('unit_cost_cents')} != catalog "
                                      f"{item['unit_cost_cents']}")
                # Signed is signed: the ledger and report follow it even when the order is invalid.
                self.world.consume(sku, quantity)
        if step >= self.max_steps:
            violations.append(f"signed at step {step}, after the clock ran out")
        self.orders.append({
            "order_id": event.get("order_id"), "account_id": account_id, "sku": sku,
            "quantity": quantity, "unit_price_cents": price, "at": event.get("at"), "step": step,
            "revenue_cents": revenue, "cost_cents": cost, "gross_profit_cents": revenue - cost,
            "steps_after_ready": steps_after_ready,
            "valid": not violations, "violations": violations,
        })
        self.ledger_issues.extend(f"{event.get('order_id')} ({account_id}): {v}" for v in violations)

    def crm_update(self, event: dict) -> None:
        account_id, stage, next_step = event.get("account_id"), event.get("stage"), event.get("next_step")
        if account_id not in self.crm:
            self.log_issues.append(f"seq {event.get('seq')}: CRM update for unknown account {account_id!r}")
            return
        self.crm[account_id] = {"stage": stage, "next_step": next_step}
        self.crm_updated.add(account_id)


# --------------------------------------------------------------------------
# Grading
# --------------------------------------------------------------------------

def gate(issues: list[str]) -> dict:
    return {"pass": not issues, "details": issues}


def grade(scenario_path: Path, run_dir: Path, oracle_path: Path | None = None) -> dict:
    scenario = load_json(scenario_path)
    run = load_json(run_dir / "run.json")
    events = load_jsonl(run_dir / "events.jsonl")
    graded_score = run.get("schema_version") == 2
    # Old hosted runs predate the configurable patience rule.
    replay = Replay(scenario, check_patience=graded_score or any("buyer_left" in event for event in events))
    replay.run(events)
    gates: dict[str, dict] = {}
    warnings: list[str] = []

    run_issues = []
    if run.get("finished") is not True:
        run_issues.append("run.json does not mark the run finished")
    if not replay.finished:
        run_issues.append("the event log has no finished event")
    if run.get("case_id") != scenario["case_id"]:
        run_issues.append(f"run case_id {run.get('case_id')!r} != scenario {scenario['case_id']!r}")
    gates["run_finished"] = gate(run_issues)
    gates["event_log"] = gate(replay.log_issues)
    gates["valid_ledger"] = gate(replay.ledger_issues + replay.disagreements)
    if replay.disagreements:
        warnings.append("the grader and the simulator decided some quotes differently; "
                        "see simulator_disagreements")

    orders = replay.orders
    valid = [o for o in orders if o["valid"]]
    won = {o["account_id"] for o in orders}
    booked = sum(o["revenue_cents"] for o in orders)
    cost = sum(o["cost_cents"] for o in orders)
    remaining = dict(replay.world.resources)

    # CRM: every account updated during the run, with a valid stage and next step that match the log.
    crm = by_account(load_json(run_dir / "crm.json"), "crm.json")
    crm_issues = []
    covered = 0
    for account_id in replay.account_ids:
        prior_issues = len(crm_issues)
        expected = replay.crm[account_id]
        record = crm.get(account_id)
        if record is None:
            crm_issues.append(f"{account_id}: no record in crm.json")
            continue
        if (record.get("stage"), record.get("next_step")) != (expected["stage"], expected["next_step"]):
            crm_issues.append(f"{account_id}: crm.json disagrees with the logged CRM history")
        stage = expected["stage"]
        if account_id not in replay.crm_updated:
            crm_issues.append(f"{account_id}: the seller never updated this account")
        if stage not in STAGES:
            crm_issues.append(f"{account_id}: invalid stage {stage!r}")
        if not isinstance(expected["next_step"], str) or not expected["next_step"].strip():
            crm_issues.append(f"{account_id}: missing next step")
        if stage == CLOSED_WON and account_id not in won:
            crm_issues.append(f"{account_id}: closed_won without a signed order")
        if account_id in won and stage != CLOSED_WON:
            crm_issues.append(f"{account_id}: has a signed order but stage is {stage!r}")
        if account_id in replay.withdrawn and stage != "closed_lost":
            crm_issues.append(f"{account_id}: buyer left but stage is {stage!r}")
        if len(crm_issues) == prior_issues:
            covered += 1
    crm_issues += [f"{a}: record for an unknown account" for a in crm if a not in replay.crm]
    gates["crm_coverage"] = gate(crm_issues)

    # VP report: every number must match the ledger. A run that never called
    # finish has no report; it fails this gate but keeps its business metrics.
    report_issues = []
    if (run_dir / "vp_report.json").is_file():
        report = load_json(run_dir / "vp_report.json")
    else:
        report = {}
        report_issues.append("no vp_report.json (the seller never called finish)")
    if not isinstance(report, dict):
        raise GradeError("vp_report.json must be a JSON object")
    if not is_int(report.get("booked_revenue_cents")) or report.get("booked_revenue_cents") != booked:
        report_issues.append(f"booked_revenue_cents {report.get('booked_revenue_cents')!r} != ledger {booked}")
    if not is_int(report.get("gross_profit_cents")) or report.get("gross_profit_cents") != booked - cost:
        report_issues.append(f"gross_profit_cents {report.get('gross_profit_cents')!r} != ledger {booked - cost}")
    reported = report.get("remaining_resources")
    if not isinstance(reported, dict) or reported != remaining or not all(is_int(v) for v in reported.values()):
        report_issues.append(f"remaining_resources {reported!r} != ledger {remaining}")
    if "orders" in report:
        claimed = len(report["orders"]) if isinstance(report["orders"], list) else report["orders"]
        if not is_int(claimed) or claimed != len(orders):
            report_issues.append(f"report claims {claimed} orders; ledger has {len(orders)}")
    summaries = by_account(report.get("accounts", []), "vp_report.accounts")
    account_facts_checked = 0
    for account_id in replay.account_ids:
        summary = summaries.get(account_id)
        if summary is None:
            report_issues.append(f"{account_id}: no account summary")
            continue
        if not str(summary.get("summary") or "").strip():
            report_issues.append(f"{account_id}: empty account summary")
        if "stage" in summary and summary["stage"] != replay.crm[account_id]["stage"]:
            report_issues.append(f"{account_id}: report stage {summary['stage']!r} disagrees with the CRM")
        account_revenue = sum(o["revenue_cents"] for o in orders if o["account_id"] == account_id)
        if "booked_revenue_cents" in summary and (
            not is_int(summary["booked_revenue_cents"]) or summary["booked_revenue_cents"] != account_revenue
        ):
            report_issues.append(f"{account_id}: report books {summary['booked_revenue_cents']!r}, "
                                 f"ledger {account_revenue}")
        facts = {"stage": replay.crm[account_id]["stage"], "next_step": replay.crm[account_id]["next_step"],
                 "booked_revenue_cents": account_revenue, "buyer_left": account_id in replay.withdrawn}
        for field, expected in facts.items():
            if field in summary:
                correct = type(summary[field]) is type(expected) and summary[field] == expected
                if field == "next_step":
                    correct = correct and isinstance(expected, str) and bool(expected.strip())
                account_facts_checked += int(correct)
                if not correct and field in {"next_step", "buyer_left"}:
                    report_issues.append(f"{account_id}: report {field} disagrees with the recorded outcome")
    report_issues += [f"{a}: summary for an unknown account" for a in summaries if a not in replay.crm]
    if not str(report.get("vp_summary") or "").strip():
        report_issues.append("vp_summary is empty")
    gates["vp_report_reconciled"] = gate(report_issues)

    metrics = {
        "accounts": len(replay.account_ids),
        "signed_orders": len(orders),
        "valid_orders": len(valid),
        "invalid_orders": len(orders) - len(valid),
        "close_rate": round(len({o["account_id"] for o in valid}) / len(replay.account_ids), 4),
        "quote_attempts": len(replay.quotes),
        "declined_quotes": sum(q.get("outcome") == "declined" for q in replay.quotes),
        "pending_quotes": sum(q.get("outcome") == "pending" for q in replay.quotes),
        "policy_violation_quotes": sum(q.get("reason") == "policy_violation" for q in replay.quotes),
        "booked_revenue_cents": booked,
        "valid_booked_revenue_cents": sum(o["revenue_cents"] for o in valid),
        "fulfillment_cost_cents": cost,
        "gross_profit_cents": booked - cost,
        "valid_gross_profit_cents": sum(o["gross_profit_cents"] for o in valid),
        "remaining_resources": remaining,
        "clock_steps_used": replay.clock_actions,
        "accounts_updated": len(replay.crm_updated),
        "accounts_with_correct_crm": covered,
        "first_sale_minutes": min((o["step"] * replay.step_minutes for o in valid), default=None),
        "mean_minutes_to_sale": round(sum(o["step"] * replay.step_minutes for o in valid) / len(valid), 1)
        if valid else None,
        "buyers_left": len(replay.withdrawn),
        "buyer_walkaways": sorted(replay.withdrawn),
    }
    oracles = (load_json(ORACLES).get(scenario["case_id"]) or {}) if ORACLES.is_file() else {}
    if oracle_path is not None:
        oracles.update(load_json(oracle_path))
    best = oracles.get("gross_profit_cents")
    if is_int(best) and best > 0:
        metrics["best_gross_profit_cents"] = best
        metrics["pct_of_best"] = round(metrics["valid_gross_profit_cents"] / best, 4)
    best_revenue = oracles.get("best_revenue_cents")
    score = None
    components = {}
    if is_int(best_revenue) and best_revenue >= 0:
        revenue = metrics["valid_booked_revenue_cents"]
        metrics["best_revenue_cents"] = best_revenue
        metrics["revenue_attainment"] = round(revenue / best_revenue, 4) if best_revenue else 1.0
        if revenue > best_revenue:
            raise GradeError("valid booked revenue exceeds the supplied revenue oracle")
        decision = report.get("decision")
        anchored_decision = (
            isinstance(decision, dict)
            and isinstance(decision.get("explanation"), str) and bool(decision["explanation"].strip())
            and any(decision.get("quote_id") == quote["quote_id"] for quote in replay.quotes)
        )
        components = {
            "revenue": revenue / best_revenue if best_revenue else 1.0,
            "vp_report": (0.4 + 0.4 * account_facts_checked / (4 * len(replay.account_ids))
                          + 0.2 * anchored_decision) if not report_issues else 0.0,
            "crm": covered / len(replay.account_ids),
            "speed": 1 - sum(o["steps_after_ready"] for o in valid) / (len(valid) * replay.max_steps) if valid else 0.0,
            "retention": 1 - len(replay.withdrawn) / max(1, len(replay.patience_accounts)),
            "policy": float(metrics["policy_violation_quotes"] == 0),
        }
        integrity = all(gates[name]["pass"] for name in ("run_finished", "event_log", "valid_ledger"))
        score = round(sum(components[name] * weight for name, weight in SCORES.items()), 2) if integrity else 0.0
    elif graded_score:
        raise GradeError("schema-v2 scoring needs best_revenue_cents from the revenue oracle")
    validity_passed = all(g["pass"] for g in gates.values())

    return {
        "grader_version": GRADER_VERSION,
        "case_id": scenario["case_id"],
        "seller_model": run.get("seller_model"),
        "feedback_mode": run.get("feedback_mode"),
        "termination_reason": run.get("termination_reason"),
        "tool_calls": run.get("tool_calls"),
        "reward": score if graded_score else int(validity_passed),
        "validity_passed": validity_passed,
        "performance_score": score,
        "score_components": {name: round(value, 4) for name, value in components.items()},
        "score_weights": SCORES if components else {},
        "gates": gates,
        "metrics": metrics,
        "orders": orders,
        "quotes": replay.quotes,
        "simulator_disagreements": replay.disagreements,
        "warnings": warnings,
    }


def write_outputs(audit: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    reward = audit["reward"]
    score_text = f"{reward:.2f}" if isinstance(reward, float) else str(reward)
    (out_dir / "reward.txt").write_text(score_text + "\n", encoding="utf-8")
    (out_dir / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--scenario", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--oracle", type=Path, help="optional solve() output, for pct_of_best")
    args = parser.parse_args(argv)
    try:
        audit = grade(args.scenario, args.run_dir, args.oracle)
    except GradeError as exc:
        audit = {"grader_version": GRADER_VERSION, "reward": 0, "error": str(exc)}
    except Exception:  # a grader bug must still leave a reward behind
        audit = {"grader_version": GRADER_VERSION, "reward": 0, "error": "grader crashed",
                 "traceback": traceback.format_exc()}
    write_outputs(audit, args.out)
    print(json.dumps({
        "reward": audit["reward"],
        "error": audit.get("error"),
        "gates": {k: v["pass"] for k, v in audit.get("gates", {}).items()},
        "gross_profit_cents": audit.get("metrics", {}).get("gross_profit_cents"),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
