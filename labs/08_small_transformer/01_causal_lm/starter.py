"""Implement both functions, preserving the computation graph."""

from torch import Tensor


def window_attention(q: Tensor, k: Tensor, v: Tensor, window: int) -> Tensor:
    """Return local causal attention on [batch, heads, time, depth]."""
    raise NotImplementedError("Apply the left and right limits before normalization")


def next_token_loss(logits: Tensor, ids: Tensor, lengths: Tensor) -> Tensor:
    """Return scalar mean cross-entropy over valid next-token predictions."""
    raise NotImplementedError("Align targets and exclude padded transitions")
