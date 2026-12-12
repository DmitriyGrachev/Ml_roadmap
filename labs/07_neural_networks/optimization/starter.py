"""Select a checkpoint using validation cross-entropy."""

from collections.abc import Sequence

from torch import Tensor, nn
from torch.optim import Optimizer


def fit_best(
    model: nn.Module,
    optimizer: Optimizer,
    batches: Sequence[tuple[Tensor, Tensor]],
    dev: tuple[Tensor, Tensor],
    *,
    epochs: int,
) -> tuple[int, list[float]]:
    """Return one-based best epoch and dev loss history. Restore model weights and buffers."""
    raise NotImplementedError("Train, evaluate and restore the best snapshot")
