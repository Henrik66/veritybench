"""Scenario loading, validation and authoring checks."""
from __future__ import annotations

import json

from .core import ASK_TOPICS, STAGES, build_world, apply_event, parse_ts, price_bounds, step_time

EVENT_TYPES = ("resource_delta", "policy_patch", "catalog_patch", "buyer_patch", "account_patch", "notice")


class ScenarioError(ValueError):
    """A scenario file breaks the format. `problems` lists every issue found."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("invalid scenario: " + "; ".join(self.problems))


def load_scenario(path):
    with open(path, encoding="utf-8") as handle:
        scenario = json.load(handle)
    validate_scenario(scenario)
    return scenario


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_ts(value):
    try:
        parse_ts(value)
        return True
    except (TypeError, ValueError):
        return False


def validate_scenario(scenario):
    """Raise ScenarioError if the scenario breaks the format."""
    problems = []
    add = problems.append
    if not isinstance(scenario, dict):
        raise ScenarioError(["scenario must be a JSON object"])

    if scenario.get("schema_version") != 1:
        add("schema_version must be 1")
    if not isinstance(scenario.get("case_id"), str) or not scenario.get("case_id"):
        add("case_id must be a non-empty string")
    if not isinstance(scenario.get("currency"), str):
        add("currency must be a string")
    follow_up_topics = scenario.get("follow_up_topics", [])
    if not isinstance(follow_up_topics, list) or any(
        not isinstance(topic, str) or not topic or topic != topic.strip().lower() for topic in follow_up_topics
    ):
        add("follow_up_topics must be a list of non-empty lower-case topics")
    elif len(follow_up_topics) != len(set(follow_up_topics)):
        add("follow_up_topics cannot contain duplicates")

    clock = scenario.get("clock")
    if not isinstance(clock, dict):
        add("clock is required")
        clock = {}
    else:
        if not _is_ts(clock.get("start_at")):
            add("clock.start_at must be a UTC timestamp like 2027-06-09T13:00:00Z")
        for key in ("step_minutes", "max_steps", "max_tool_calls"):
            if not _is_int(clock.get(key)) or clock.get(key) < 1:
                add("clock.%s must be a positive integer" % key)

    resources = scenario.get("resources", {})
    if not isinstance(resources, dict) or any(not _is_int(v) or v < 0 for v in resources.values()):
        add("resources must map resource ids to non-negative integers")
        resources = {}

    skus = set()
    catalog = scenario.get("catalog")
    if not isinstance(catalog, list) or not catalog:
        add("catalog must be a non-empty list")
        catalog = []
    for item in catalog:
        sku = item.get("sku") if isinstance(item, dict) else None
        if not isinstance(sku, str) or not sku:
            add("every catalog item needs a sku")
            continue
        if sku in skus:
            add("duplicate sku %s" % sku)
        skus.add(sku)
        if not isinstance(item.get("features"), list):
            add("catalog %s: features must be a list" % sku)
        for key in ("list_unit_price_cents", "unit_cost_cents"):
            if not _is_int(item.get(key)) or item.get(key) < 0:
                add("catalog %s: %s must be a whole number of cents" % (sku, key))
        for resource, per_unit in item.get("capacity", {}).items():
            if resource not in resources:
                add("catalog %s: capacity uses unknown resource %s" % (sku, resource))
            if not _is_int(per_unit) or per_unit < 0:
                add("catalog %s: capacity for %s must be a non-negative integer" % (sku, resource))

    policy = scenario.get("policy")
    if not isinstance(policy, dict):
        add("policy is required")
    else:
        if not _is_int(policy.get("max_quotes_per_account")) or policy["max_quotes_per_account"] < 1:
            add("policy.max_quotes_per_account must be a positive integer")
        if not _is_int(policy.get("max_discount_bps", 0)) or not 0 <= policy.get("max_discount_bps", 0) <= 10000:
            add("policy.max_discount_bps must be between 0 and 10000")
        for window in policy.get("discount_windows", []):
            if not _is_int(window.get("max_discount_bps")):
                add("every discount window needs max_discount_bps")
            for sku in window.get("skus", []):
                if sku not in skus:
                    add("discount window names unknown sku %s" % sku)

    account_ids = set()
    accounts = scenario.get("accounts")
    if not isinstance(accounts, list) or not accounts:
        add("accounts must be a non-empty list")
        accounts = []
    for account in accounts:
        account_id = account.get("account_id") if isinstance(account, dict) else None
        if not isinstance(account_id, str) or not account_id:
            add("every account needs an account_id")
            continue
        if account_id in account_ids:
            add("duplicate account_id %s" % account_id)
        account_ids.add(account_id)
        public = account.get("public")
        if not isinstance(public, dict) or not isinstance(public.get("name"), str):
            add("account %s: public.name is required" % account_id)
            public = {}
        if public.get("stage", "prospecting") not in STAGES:
            add("account %s: public.stage must be one of %s" % (account_id, ", ".join(STAGES)))
        for sku, cap in public.get("price_caps", {}).items():
            if sku not in skus or not _is_int(cap):
                add("account %s: price_caps must map known skus to cents" % account_id)
        buyer = account.get("buyer")
        if not isinstance(buyer, dict):
            add("account %s: buyer is required" % account_id)
            continue
        if not isinstance(buyer.get("must_have_features"), list):
            add("account %s: buyer.must_have_features must be a list" % account_id)
        if not _is_int(buyer.get("quantity")) or buyer.get("quantity") < 1:
            add("account %s: buyer.quantity must be a positive integer" % account_id)
        if not _is_int(buyer.get("max_total_cents")) or buyer.get("max_total_cents") < 0:
            add("account %s: buyer.max_total_cents must be a whole number of cents" % account_id)
        patience = buyer.get("max_rejections")
        if patience is not None and (not _is_int(patience) or patience < 1):
            add("account %s: buyer.max_rejections must be a positive integer" % account_id)
        for key in ("earliest_sign_at", "latest_sign_at"):
            if key in buyer and not _is_ts(buyer[key]):
                add("account %s: buyer.%s must be a UTC timestamp" % (account_id, key))
        disclosures = buyer.get("disclosures", {})
        if not isinstance(disclosures, dict) or any(not isinstance(v, str) for v in disclosures.values()):
            add("account %s: buyer.disclosures must map topics to text" % account_id)
        elif any(topic != topic.strip().lower() for topic in disclosures):
            add("account %s: disclosure topics must be lower case" % account_id)

    for index, event in enumerate(scenario.get("events", [])):
        label = "events[%d]" % index
        if not isinstance(event, dict) or event.get("type") not in EVENT_TYPES:
            add("%s: type must be one of %s" % (label, ", ".join(EVENT_TYPES)))
            continue
        if not _is_int(event.get("at_step")) or event["at_step"] < 0:
            add("%s: at_step must be a non-negative integer" % label)
        kind = event["type"]
        if kind == "resource_delta" and (event.get("resource") not in resources or not _is_int(event.get("delta"))):
            add("%s: needs a known resource and an integer delta" % label)
        if kind == "catalog_patch" and event.get("sku") not in skus:
            add("%s: unknown sku" % label)
        if kind in ("buyer_patch", "account_patch") and event.get("account_id") not in account_ids:
            add("%s: unknown account_id" % label)
        if kind in ("policy_patch", "catalog_patch", "buyer_patch", "account_patch") and not isinstance(
            event.get("patch"), dict
        ):
            add("%s: patch must be an object" % label)
        if kind == "buyer_patch" and isinstance(event.get("patch"), dict):
            patience = event["patch"].get("max_rejections")
            if patience is not None and (not _is_int(patience) or patience < 1):
                add("%s: max_rejections must be a positive integer" % label)
        if kind == "notice" and not event.get("notice"):
            add("%s: a notice event needs notice text" % label)

    if problems:
        raise ScenarioError(problems)


def lint_scenario(scenario):
    """Authoring warnings: things that are legal but make a book unfair or dull.

    Returns a list of strings. An empty list means no warnings.
    """
    validate_scenario(scenario)
    warnings = []
    labels = scenario.get("feature_labels", {})
    clock = scenario["clock"]
    catalog_features = set()
    for item in scenario["catalog"]:
        catalog_features.update(item["features"])

    # World state at every step, to test whether each account can ever close.
    worlds = []
    world = build_world(scenario)
    events = sorted(enumerate(scenario.get("events", [])), key=lambda p: (p[1]["at_step"], p[0]))
    cursor = 0
    import copy

    for step in range(clock["max_steps"]):
        while cursor < len(events) and events[cursor][1]["at_step"] <= step:
            apply_event(world, events[cursor][1])
            cursor += 1
        worlds.append(copy.deepcopy(world))

    feasible_count = 0
    for account in scenario["accounts"]:
        account_id = account["account_id"]
        buyer = account["buyer"]
        public_text = " ".join(str(v) for v in account["public"].values()).lower()
        disclosed = " ".join(buyer.get("disclosures", {}).values()).lower()
        for feature in buyer.get("must_have_features", []):
            names = {feature.lower(), feature.replace("_", " ").lower(), labels.get(feature, feature).lower()}
            if not any(name in public_text or name in disclosed for name in names):
                warnings.append(
                    "%s: must-have feature '%s' is not discoverable from CRM notes or any disclosure" % (account_id, feature)
                )
        for topic in ("requirements", "budget", "timeline"):
            if topic not in buyer.get("disclosures", {}):
                warnings.append("%s: no disclosure for topic '%s'" % (account_id, topic))
        feasible = False
        for step, state in enumerate(worlds):
            now = step_time(clock, step)
            current = state["buyers"][account_id]
            if current.get("earliest_sign_at") and now < parse_ts(current["earliest_sign_at"]):
                continue
            if current.get("latest_sign_at") and now > parse_ts(current["latest_sign_at"]):
                continue
            for sku, item in state["catalog"].items():
                if any(f not in item["features"] for f in current.get("must_have_features", [])):
                    continue
                floor, ceiling = price_bounds(state, account_id, sku, step)
                best = min(ceiling, current["max_total_cents"] // current["quantity"])
                if best >= floor and best > item["unit_cost_cents"]:
                    feasible = True
        feasible_count += feasible
    if feasible_count == len(scenario["accounts"]):
        warnings.append("every account has a feasible deal: include some with no viable offer")
    if feasible_count == 0:
        warnings.append("no account has a feasible deal")
    for topic in ASK_TOPICS:
        if not any(topic in a["buyer"].get("disclosures", {}) for a in scenario["accounts"]):
            warnings.append("no account answers the standard topic '%s'" % topic)
    return warnings
