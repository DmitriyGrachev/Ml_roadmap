"""Learner experiment. Fit one scale per output channel and compare predictions."""

from torch import Tensor


def quantize_rows(weight: Tensor) -> tuple[Tensor, Tensor]:
    """Return int8 codes [out, in] and FP32 scales [out, 1] for a finite FP32 matrix."""
    raise NotImplementedError("Handle silent channels and outliers independently")


def compare_outputs(baseline: Tensor, candidate: Tensor, targets: Tensor) -> dict[str, float]:
    """Return top1_agreement and delta_nll for already aligned tokens, excluding -100."""
    raise NotImplementedError("Compare the same valid positions with the same weights")
