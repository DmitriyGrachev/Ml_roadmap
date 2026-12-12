"""Your implementation. Keep the report and the examples independent."""

from collections.abc import Mapping, Sequence


def plan_steps(n_train: int, batch_size: int, *, pilot: int = 20) -> tuple[int, ...]:
    """Unique ascending steps for a pilot and one and two complete passes."""
    raise NotImplementedError("Plan the checkpoints, retaining partial batches")


def count_exposure(
    train_ids: Sequence[str], batches: Sequence[Sequence[str]], batch_size: int
) -> tuple[int, int]:
    """Check shuffled batches without replacement. Return (visits, distinct IDs)."""
    raise NotImplementedError("Validate each pass and measure the observed prefix")


def select_checkpoint(validation_macro_f1: Mapping[int, float]) -> int:
    """Return the earliest step among maxima on a single validation split."""
    raise NotImplementedError("Choose only from finite validation scores")
