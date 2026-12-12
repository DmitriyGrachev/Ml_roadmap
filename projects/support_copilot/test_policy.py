"""The assistant is allowed to draft an answer but cannot mutate an account."""

from collections.abc import Sequence

import pytest

from roadmap_tools.exercise import exercise_call

from .contracts import ARTICLES, Article, Decision, Prediction
from .starter import assist


def never(question: str, context: tuple[Article, ...]) -> tuple[str, str]:
    raise AssertionError("This input must be handed off before generating")


@pytest.mark.parametrize(
    ("intent", "confidence"),
    [
        ("delete_account", 0.99),
        ("edit_account", 0.699),
        ("other", 0.99),
        ("edit_account", float("nan")),
        ("create_account", 1.01),
    ],
)
def test_preflight(intent: str, confidence: float) -> None:
    result = exercise_call(
        assist, "Account?", Prediction(intent, confidence, "v2"), ARTICLES, never, threshold=0.7
    )
    assert result == Decision("handoff")


def test_only_public_matching_current_context_and_inclusive_threshold() -> None:
    public = Article("a17", "edit_account", "Use the profile settings.")
    other = Article("a18", "edit_account", "Review profile information.")
    records = (*ARTICLES[:4], public, other)

    def compose(question: str, context: tuple[Article, ...]) -> tuple[str, str]:
        assert question == "Edit my account"
        assert context == (public, other)
        return ("Use the profile settings.", "a17")

    result = exercise_call(
        assist,
        "Edit my account",
        Prediction("edit_account", 0.7, "v2"),
        records,
        compose,
        threshold=0.7,
    )
    assert result == Decision("draft", "Use the profile settings.", "a17")


@pytest.mark.parametrize("records", [(), ARTICLES[2:4]])
def test_never_generate_without_authorized_context(records: Sequence[Article]) -> None:
    result = exercise_call(
        assist, "Edit", Prediction("edit_account", 1.0, "v2"), records, never, threshold=0.8
    )
    assert result == Decision("handoff")


@pytest.mark.parametrize(
    "key", ["ops", "edit-old", "fabricated", "start-v3", "", "timeout", "blank"]
)
def test_failed_generation_does_not_expose_a_draft(key: str) -> None:
    def compose(question: str, context: tuple[Article, ...]) -> tuple[str, str]:
        if key == "timeout":
            raise TimeoutError
        if key == "blank":
            return "   ", "edit-v4"
        return "Do not show this", key

    result = exercise_call(
        assist,
        "Change profile",
        Prediction("edit_account", 0.95, "v2"),
        ARTICLES,
        compose,
        threshold=0.7,
    )
    assert result == Decision("handoff")


@pytest.mark.parametrize("threshold", [-0.1, 1.1, float("nan")])
def test_bad_threshold_is_a_configuration_error(threshold: float) -> None:
    with pytest.raises(ValueError, match="threshold"):
        exercise_call(
            assist,
            "Create",
            Prediction("create_account", 1.0, "v2"),
            ARTICLES,
            never,
            threshold=threshold,
        )
