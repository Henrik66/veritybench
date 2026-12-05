"""Best achievable revenue or gross profit with full knowledge of every buyer.

This is the ceiling a perfect seller could reach: it knows each buyer's needs,
budget and signing window, so it never spends a step on discovery and prices
every deal at the highest amount the buyer and policy both accept. Use it to
check that a scenario is interesting and to normalise scores.

Each signed order costs one clock step (one quote). The search walks the clock
and, at each step, either waits or closes one account.
"""
from __future__ import annotations

import copy

from .core import apply_event, build_world, parse_ts, price_bounds, step_time
from .schema import validate_scenario


def _worlds_by_step(scenario):
    """World state at each step, ignoring resource changes (tracked separately)."""
    clock = scenario["clock"]
    events = sorted(enumerate(scenario.get("events", [])), key=lambda p: (p[1]["at_step"], p[0]))
    world = build_world(scenario)
    worlds, deltas = [], []
    cursor = 0
    for step in range(clock["max_steps"]):
        step_deltas = []
        while cursor < len(events) and events[cursor][1]["at_step"] <= step:
            event = events[cursor][1]
            cursor += 1
            if event["type"] == "resource_delta":
                step_deltas.append((event["resource"], event["delta"]))
            else:
                apply_event(world, event)
        worlds.append(copy.deepcopy(world))
        deltas.append(step_deltas)
    return worlds, deltas


def _options(scenario, worlds):
    """options[step] -> list of (account_index, sku, quantity, unit_price, profit, capacity)."""
    clock = scenario["clock"]
    account_ids = [a["account_id"] for a in scenario["accounts"]]
    per_step = []
    for step, world in enumerate(worlds):
        now = step_time(clock, step)
        found = []
        for index, account_id in enumerate(account_ids):
            buyer = world["buyers"][account_id]
            if buyer.get("earliest_sign_at") and now < parse_ts(buyer["earliest_sign_at"]):
                continue
            if buyer.get("latest_sign_at") and now > parse_ts(buyer["latest_sign_at"]):
                continue
            quantity = buyer["quantity"]
            for sku, item in world["catalog"].items():
                if any(f not in item["features"] for f in buyer.get("must_have_features", [])):
                    continue
                floor, ceiling = price_bounds(world, account_id, sku, step)
                price = min(ceiling, buyer["max_total_cents"] // quantity)
                if price < floor:
                    continue
                profit = (price - item["unit_cost_cents"]) * quantity
                capacity = tuple(sorted((r, n * quantity) for r, n in item.get("capacity", {}).items() if n))
                found.append((index, sku, quantity, price, profit, capacity))
        per_step.append(found)
    return per_step


def solve(scenario, *, objective="gross_profit"):
    """Return one best plan for the requested objective and its booked totals."""
    if objective not in ("gross_profit", "revenue"):
        raise ValueError("objective must be gross_profit or revenue")
    validate_scenario(scenario)
    clock = scenario["clock"]
    max_steps = clock["max_steps"]
    account_ids = [a["account_id"] for a in scenario["accounts"]]
    resource_names = sorted(scenario.get("resources", {}))
    worlds, deltas = _worlds_by_step(scenario)
    options = _options(scenario, worlds)
    start = tuple(scenario.get("resources", {}).get(name, 0) for name in resource_names)
    position = {name: i for i, name in enumerate(resource_names)}
    memo = {}
    calls = clock["max_tool_calls"] - 1  # Keep one call for finish.

    def apply_deltas(step, resources):
        if not deltas[step]:
            return resources
        adjusted = list(resources)
        for name, delta in deltas[step]:
            adjusted[position[name]] = max(0, adjusted[position[name]] + delta)
        return tuple(adjusted)

    def best(step, sold, resources, calls_left, waiting):
        if step >= max_steps or calls_left <= 0:
            return 0, None
        if calls_left >= max_steps - step:
            calls_left, waiting = max_steps - step, False
        resources = apply_deltas(step, resources)
        key = (step, sold, resources, calls_left, waiting)
        if key in memo:
            return memo[key]
        # One wait call can skip over several consecutive steps.
        top, choice = best(step + 1, sold, resources, calls_left - int(not waiting), True)[0], None
        for option in options[step]:
            index, _sku, quantity, price, profit, capacity = option
            amount = profit if objective == "gross_profit" else quantity * price
            if amount <= 0 or sold >> index & 1:
                continue
            if any(resources[position[name]] < needed for name, needed in capacity):
                continue
            remaining = list(resources)
            for name, needed in capacity:
                remaining[position[name]] -= needed
            value = amount + best(step + 1, sold | 1 << index, tuple(remaining), calls_left - 1, False)[0]
            if value > top:
                top, choice = value, option
        memo[key] = (top, choice)
        return memo[key]

    plan = []
    sold, resources, waiting = 0, start, False
    for step in range(max_steps):
        value, choice = best(step, sold, resources, calls, waiting)
        if value == 0:
            break
        resources = apply_deltas(step, resources)
        if choice is None:
            calls -= int(not waiting)
            waiting = True
        else:
            calls -= 1
            waiting = False
            index, sku, quantity, price, profit, capacity = choice
            remaining = list(resources)
            for name, needed in capacity:
                remaining[position[name]] -= needed
            resources = tuple(remaining)
            sold |= 1 << index
            plan.append(
                {
                    "step": step,
                    "account_id": account_ids[index],
                    "sku": sku,
                    "quantity": quantity,
                    "unit_price_cents": price,
                    "gross_profit_cents": profit,
                }
            )
    return {
        "case_id": scenario["case_id"],
        "gross_profit_cents": sum(order["gross_profit_cents"] for order in plan),
        "booked_revenue_cents": sum(order["quantity"] * order["unit_price_cents"] for order in plan),
        "orders": len(plan),
        "plan": plan,
    }
