"""Geometry of a fixed two-dimensional map, worked by hand before checking NumPy."""

import numpy as np
from numpy.typing import NDArray


def trace() -> dict[str, NDArray[np.float64]]:
    x = np.array([4.0, 2.0])
    parallel = np.array([3.0, 3.0])
    a = np.array([[0.0, 3.0], [1.0, 0.0]])
    # Right basis [e2, e1], left basis [e1, e2], from the two input arrows.
    right = np.array([[0.0, 1.0], [1.0, 0.0]])
    scales = np.array([3.0, 1.0])
    first = np.array([[0.0, 3.0], [0.0, 0.0]])
    return {
        "parallel": parallel,
        "residual": x - parallel,
        "image": a @ x,
        "gram": a.T @ a,
        "by_hand": np.eye(2) @ np.diag(scales) @ right.T,
        "singular_values": np.linalg.svd(a, compute_uv=False),
        "rank_one_image": first @ x,
    }


if __name__ == "__main__":
    for key, value in trace().items():
        print(key, value)
