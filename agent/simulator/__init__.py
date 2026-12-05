"""Deterministic sales-book simulator for the revenue benchmark."""
from .core import (
    ASK_TOPICS,
    FEEDBACK_MODES,
    STAGES,
    Simulator,
    allowed_discount_bps,
    evaluate_quote,
    price_bounds,
    step_time,
)
from .oracle import solve
from .schema import ScenarioError, lint_scenario, load_scenario, validate_scenario

__all__ = [
    "ASK_TOPICS",
    "FEEDBACK_MODES",
    "STAGES",
    "ScenarioError",
    "Simulator",
    "allowed_discount_bps",
    "evaluate_quote",
    "lint_scenario",
    "load_scenario",
    "price_bounds",
    "solve",
    "step_time",
    "validate_scenario",
]
