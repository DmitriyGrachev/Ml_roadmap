"""Practice differentiating binary log loss and testing an arbitrary derivative."""

from collections.abc import Callable

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]


def loss_gradient(x: Array, y: Array, theta: Array) -> tuple[float, Array]:
    """Return mean binary log loss and analytic derivative, bias in theta[-1]."""
    raise NotImplementedError("Differentiate binary log loss from logits")


def central_gradient(f: Callable[[Array], float], theta: Array, h: float = 1e-5) -> Array:
    """Differentiate the scalar function at theta by central differences."""
    raise NotImplementedError("Probe each direction twice without modifying the input")
