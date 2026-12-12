"""Small constructed examples protect the evaluation protocol. No network or model."""

from dataclasses import asdict
from typing import Any

import pytest

from roadmap_tools import exercise_call

from .. import runtime as rt
from .audit import replay, validate_cohort
from .starter import cost_by_threshold


def cohort() -> list[dict[str, Any]]:
    """Fabricated parser inputs only. They are not independent evidence for grading."""
    cases = []
    for template in rt.teacher_cases():
        kind = template["kind"]
        for i in range(9 if kind == "answerable" else 4):
            uid = f"{template['case_id']}-{i}"
            row = dict(template, case_id=uid, family=template["case_id"], query=f"case {uid}")
            if kind == "answerable" and i % 2:
                row.update(relevant_ids=["A-HOURS@1:p1"], expected_answers=["10:00"])
            cases.append(row)
    return cases


def test_class_balance_reverses_the_accuracy_winner() -> None:
    dev = rt.teacher_cases()[:5]
    scores = dict(zip([row["case_id"] for row in dev], [0.6, 0.7, 0.7, None, None], strict=True))
    result = rt.calibration(dev, scores)
    grid = result["grid"]
    assert grid[-1]["accuracy"] == 0.8
    assert grid[-1]["balanced_accuracy"] == 0.5
    assert grid[2]["accuracy"] == 0.6
    assert grid[2]["balanced_accuracy"] == 0.75
    assert result["selected"] == 0.5


def test_reject_holdout_single_class_and_nan() -> None:
    dev = rt.teacher_cases()[:5]
    scores = dict.fromkeys([row["case_id"] for row in dev], 0.65)
    with pytest.raises(ValueError, match="only dev"):
        rt.calibration(dev, dict(scores, heldout=0.85))
    with pytest.raises(ValueError, match="only dev"):
        rt.calibration(dev, dict(scores, **{dev[0]["case_id"]: float("nan")}))
    with pytest.raises(ValueError, match="both"):
        rt.calibration(dev[1:], {row["case_id"]: 0.65 for row in dev[1:]})
    with pytest.raises(ValueError, match="dev only"):
        rt.calibration(rt.teacher_cases(), {c["case_id"]: 0.9 for c in rt.teacher_cases()})


def test_ties_prefer_recall_then_highest_threshold() -> None:
    dev = rt.teacher_cases()[:2]
    result = rt.calibration(dev, {row["case_id"]: 0.65 for row in dev})
    assert result["selected"] == 0.65


def test_failures_never_earn_credit_and_are_not_counted_as_refusals() -> None:
    actual = rt.decisions(
        [True, True, True, False, False, False],
        ["answer", "no_answer", "provider_error", "answer", "no_answer", "invalid_output"],
    )
    assert actual["failures"] == 2
    assert actual["false_refusals"] == actual["false_answers"] == 1
    assert actual["balanced_accuracy"] == pytest.approx(1 / 3)
    assert rt.decisions([True], ["no_answer"])["balanced_accuracy"] is None


def test_cohort_requires_size_variety_independence_and_credible_gold() -> None:
    rows = cohort()
    validate_cohort(rows)
    with pytest.raises(ValueError, match="50 cases"):
        validate_cohort(rows[:-1])
    with pytest.raises(ValueError, match="unique"):
        validate_cohort([*rows[:-1], dict(rows[-1], query="  CASE HOLDOUT-AMBIGUOUS-2 ")])
    with pytest.raises(ValueError, match="family"):
        validate_cohort([*rows[:-1], dict(rows[-1], family=rows[0]["family"])])
    with pytest.raises(ValueError, match="accessible evidence"):
        validate_cohort([dict(rows[0], revoked_ids=rows[0]["relevant_ids"]), *rows[1:]])
    with pytest.raises(ValueError, match="gold"):
        validate_cohort([dict(rows[0], expected_answers=["999 dpi"]), *rows[1:]])
    with pytest.raises(ValueError, match="per refusal type"):
        validate_cohort([*rows[:-3], *[dict(row, kind="missing") for row in rows[-3:]]])


@pytest.mark.parametrize("change", ["grid", "selection", "score", "baseline"])
def test_audit_replays_dev_and_heldout_decisions(change: str) -> None:
    annotations = cohort()
    dev = [row for row in annotations if row["split"] == "dev"]
    scores = {row["case_id"]: None if row["should_abstain"] else 0.7 for row in dev}
    rows = [
        {
            "case_id": ann["case_id"],
            "split": ann["split"],
            "scores": [] if ann["should_abstain"] else [0.7],
            "answer": {"status": "no_answer" if ann["should_abstain"] else "answer"},
        }
        for ann in annotations
    ]
    report: dict[str, Any] = {
        "annotations": annotations,
        "cases": rows,
        "tuning": rt.calibration(dev, scores),
        "config": asdict(rt.Config(min_score=0.65)),
        "decisions": rt.decision_report(annotations, rows),
    }
    replay(report)
    if change == "grid":
        report["tuning"]["grid"][0]["true_answers"] = 0
    elif change == "selection":
        report["config"]["min_score"] = 0.2
    elif change == "score":
        report["cases"][0]["scores"] = []
    else:
        report["decisions"]["holdout"]["always_abstain"]["balanced_accuracy"] = 1.0
    with pytest.raises(ValueError, match=r"dev|decision"):
        replay(report)


@pytest.mark.parametrize(
    ("costs", "expected", "cutoff"),
    [
        ((0.5, 3.0), {0.35: 1.0, 0.5: 3.5, 0.8: 6.0}, 0.35),
        ((3.0, 1.0), {0.35: 6.0, 0.5: 4.0, 0.8: 2.0}, 0.8),
        ((1.0, 1.0), {0.35: 2.0, 0.5: 2.0, 0.8: 2.0}, 0.8),
    ],
)
def test_learner_cost_changes_policy(
    costs: tuple[float, float], expected: dict[float, float], cutoff: float
) -> None:
    from copy import deepcopy

    grid = [
        {"threshold": 0.35, "false_answers": 2, "false_refusals": 0},
        {"threshold": 0.8, "false_answers": 0, "false_refusals": 2},
        {"threshold": 0.5, "false_answers": 1, "false_refusals": 1},
    ]
    tuning = {"split": "dev", "grid": grid, "selected": 0.5}
    original = deepcopy(tuning)
    chosen, result = exercise_call(
        cost_by_threshold, tuning, false_answer_cost=costs[0], false_refusal_cost=costs[1]
    )
    assert chosen == cutoff
    assert result == expected
    assert tuning == original


@pytest.mark.parametrize(
    "bad",
    ["holdout", "empty", "duplicate", "count", "bool", "nan", "negative", "infinite", "range"],
)
def test_learner_rejects_bad_cost_or_invalid_grid(bad: str) -> None:
    grid: list[dict[str, Any]] = [{"threshold": 0.4, "false_answers": 2, "false_refusals": 1}]
    if bad == "duplicate":
        grid *= 2
    if bad == "count":
        grid[0]["false_answers"] = -1
    if bad == "bool":
        grid[0]["false_refusals"] = True
    if bad == "nan":
        grid[0]["threshold"] = float("nan")
    if bad == "range":
        grid[0]["threshold"] = 1.01
    with pytest.raises(ValueError):  # noqa: PT011 - learner chooses diagnostic text
        exercise_call(
            cost_by_threshold,
            {
                "split": "holdout" if bad == "holdout" else "dev",
                "grid": [] if bad == "empty" else grid,
            },
            false_answer_cost=-1.0 if bad == "negative" else 1.0,
            false_refusal_cost=float("inf") if bad == "infinite" else 1.0,
        )
