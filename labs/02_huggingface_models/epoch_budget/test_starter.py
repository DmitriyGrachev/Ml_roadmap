from copy import deepcopy

import pytest

from roadmap_tools.exercise import exercise_call

from . import starter as student


@pytest.mark.parametrize(
    ("n", "batch", "pilot", "expected"),
    [(10, 4, 2, (2, 3, 6)), (8, 4, 4, (2, 4)), (2, 9, 3, (1, 2, 3)), (9, 3, 3, (3, 6))],
)
def test_transferred_schedule(n: int, batch: int, pilot: int, expected: tuple[int, ...]) -> None:
    assert exercise_call(student.plan_steps, n, batch, pilot=pilot) == expected


def test_course_schedule() -> None:
    assert exercise_call(student.plan_steps, 256, 4) == (20, 64, 128)


@pytest.mark.parametrize("args", [(True, 4, 2), (0, 1, 1), (10, -1, 2), (1, 1, 0), (1.2, 3, 1)])
def test_bad_schedule(args: tuple[object, ...]) -> None:
    with pytest.raises(ValueError, match=r".+"):
        exercise_call(student.plan_steps, *args[:2], pilot=args[2])


@pytest.mark.parametrize(
    ("batches", "expected"),
    [
        ([], (0, 0)),
        ([["c", "a"]], (2, 2)),
        ([["c", "a"], ["b"], ["b", "c"]], (5, 3)),
        ([["a", "b"], ["c"], ["c", "b"], ["a"]], (6, 3)),
    ],
)
def test_actual_exposure(batches: list[list[str]], expected: tuple[int, int]) -> None:
    original = deepcopy(batches)
    assert exercise_call(student.count_exposure, ("a", "b", "c"), batches, 2) == expected
    assert batches == original


@pytest.mark.parametrize(
    ("ids", "batches", "size"),
    [
        (["a", "a"], [], 2),
        ([], [], 2),
        ([" "], [], 2),
        (["a"], [], False),
        (["a", "b"], [["a"]], 2),
        (["a", "b", "c"], [["a", "b"], ["a"]], 2),
        (["a", "b", "c"], [["a", "b"], ["c", "a"]], 2),
        (["a", "b"], [["b", "b"]], 2),
        (["a", "b"], [["a", "dev"]], 2),
        (["a", "b"], [[]], 2),
        (["a", "b"], ["ab"], 2),
    ],
)
def test_bad_trace(ids: list[str], batches: list[object], size: int) -> None:
    with pytest.raises(ValueError, match=r".+"):
        exercise_call(student.count_exposure, ids, batches, size)


def test_validation_ties_use_earliest_step() -> None:
    scores = {128: 0.9, 64: 0.9, 20: 0.8}
    assert exercise_call(student.select_checkpoint, scores) == 64
    assert exercise_call(student.select_checkpoint, {1: 0, 2: 1.0}) == 2


@pytest.mark.parametrize(
    "scores",
    [
        {},
        {1: float("nan")},
        {2: float("inf")},
        {3: -0.01},
        {2: 1.2},
        {0: 0.3},
        {1: True},
        {True: 0.4},
        {"test": 0.8},
    ],
)
def test_bad_selection(scores: dict[object, object]) -> None:
    with pytest.raises(ValueError, match=r".+"):
        exercise_call(student.select_checkpoint, scores)
