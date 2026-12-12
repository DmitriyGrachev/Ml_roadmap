import pytest

from roadmap_tools.exercise import exercise_call

from .starter import mistake_count


@pytest.mark.parametrize(
    ("gold", "guesses", "count"),
    [
        ([], [], 0),
        (["a", "b", "a"], ["a", "b", "a"], 0),
        (["a", "b", "a"], ["b", "a", "a"], 2),
        (["edit", "edit", "delete"], ["delete", "delete", "delete"], 2),
        (["a", "B"], ["A", "b"], 2),
    ],
)
def test_mistakes(gold: list[str], guesses: list[str], count: int) -> None:
    original = gold.copy(), guesses.copy()
    result = exercise_call(mistake_count, gold, guesses)
    assert type(result) is int
    assert result == count
    assert (gold, guesses) == original


@pytest.mark.parametrize(("gold", "guesses"), [(["x"], []), (["a"], ["a", "b"])])
def test_reject_missing_predictions(gold: list[str], guesses: list[str]) -> None:
    with pytest.raises(ValueError, match="length"):
        exercise_call(mistake_count, gold, guesses)
