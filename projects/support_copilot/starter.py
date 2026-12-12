"""Build the policy used after the intent service. Implement only assist here."""

from collections.abc import Callable, Sequence

from .contracts import Article, Decision, Prediction


def assist(
    question: str,
    prediction: Prediction,
    articles: Sequence[Article],
    generate: Callable[[str, tuple[Article, ...]], tuple[str, str]],
    *,
    threshold: float,
) -> Decision:
    """Return a cited draft or hand off. See README for the full policy."""
    raise NotImplementedError("Apply the release policy before and after generation.")
