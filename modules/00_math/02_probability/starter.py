"""A histogram over the values 0, 1, ..., k-1 and a competing forecast."""

import numpy as np
from numpy.typing import NDArray

Vector = NDArray[np.float64]


def fit_counts(counts: NDArray[np.int64]) -> tuple[Vector, float, float]:
    """Return categorical MLE, mean and population variance of the outcome."""
    raise NotImplementedError("Estimate a distribution from integer event counts")


def information_loss(p: Vector, q: Vector) -> tuple[float, float, float]:
    """Return H(p), the cross-entropy H(p,q), and KL(p||q) in nats."""
    raise NotImplementedError("Account for zero mass and unsupported outcomes")
