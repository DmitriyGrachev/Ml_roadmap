"""Learner-owned sensitivity analysis on the dev grid only."""

from typing import Any


def cost_by_threshold(
    tuning: dict[str, Any], *, false_answer_cost: float, false_refusal_cost: float
) -> tuple[float, dict[float, float]]:
    """Return the chosen cutoff and total cost per cutoff. See README for the full contract."""
    raise NotImplementedError("Compare the cost of the two error types on dev")
