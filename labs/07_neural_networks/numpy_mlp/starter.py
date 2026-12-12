"""Implement the weighted objective without autograd or numerical differentiation."""

import numpy as np
from numpy.typing import NDArray

Matrix = NDArray[np.float64]
Weights = tuple[Matrix, Matrix, Matrix, Matrix]


def weighted_gradients(
    x: Matrix, y: Matrix, weights: Matrix, params: Weights
) -> tuple[float, Weights]:
    """Return weighted mean BCE and analytic gradients dW1, db1, dW2, db2."""
    raise NotImplementedError("Derive the weighted gradient for a tanh network")
