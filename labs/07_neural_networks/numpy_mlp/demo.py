"""Fit XOR with a tanh network and explicit unweighted gradients. CPU, NumPy only."""

import numpy as np
from numpy.typing import NDArray

Matrix = NDArray[np.float64]
Weights = tuple[Matrix, Matrix, Matrix, Matrix]


def unweighted(x: Matrix, y: Matrix, params: Weights) -> tuple[float, Matrix, Weights]:
    w1, b1, w2, b2 = params
    hidden = np.tanh(x @ w1 + b1)
    logits = hidden @ w2 + b2
    loss = np.mean(np.logaddexp(0.0, logits) - y * logits)
    probability = np.exp(-np.logaddexp(0.0, -logits))
    output_error = (probability - y) / x.shape[0]
    hidden_error = (output_error @ w2.T) * (1.0 - hidden**2)
    gradients = (
        x.T @ hidden_error,
        hidden_error.sum(axis=0),
        hidden.T @ output_error,
        output_error.sum(axis=0),
    )
    return float(loss), probability, gradients


def train(steps: int = 800, rate: float = 0.3) -> tuple[float, float, Matrix]:
    x = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    y = np.array([[0.0], [1.0], [1.0], [0.0]])
    rng = np.random.default_rng(42)
    params = (rng.normal(size=(2, 5)), np.zeros(5), rng.normal(size=(5, 1)), np.zeros(1))
    initial = unweighted(x, y, params)[0]
    for _ in range(steps):
        _, _, gradients = unweighted(x, y, params)
        for parameter, grad in zip(params, gradients, strict=True):
            parameter -= rate * grad
    final, prob, _ = unweighted(x, y, params)
    return initial, final, prob


if __name__ == "__main__":
    start, end, values = train()
    print(f"XOR training BCE {start:.6f} -> {end:.6f}")
    print("P(1) for 00, 10, 01, 11:", values.ravel().round(4))
