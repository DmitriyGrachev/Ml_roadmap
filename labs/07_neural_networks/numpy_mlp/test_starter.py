from importlib import import_module

import numpy as np
import pytest

from roadmap_tools.exercise import exercise_call

from .starter import Matrix, Weights

weighted_gradients = import_module("labs.07_neural_networks.numpy_mlp.starter").weighted_gradients


def objective(x: Matrix, y: Matrix, weights: Matrix, params: Weights) -> float:
    w, b, v, c = params
    logits = np.tanh(x @ w + b) @ v + c
    return float(np.average(np.logaddexp(0.0, (1.0 - 2.0 * y) * logits), weights=weights))


@pytest.mark.parametrize(("batch", "d", "h"), [(1, 2, 3), (4, 3, 2), (5, 1, 4)])
def test_against_finite_differences(batch: int, d: int, h: int) -> None:
    rng = np.random.default_rng(102 + batch)
    x = rng.normal(size=(batch, d))
    y = rng.integers(0, 2, size=(batch, 1)).astype(float)
    weights = np.arange(batch, dtype=float).reshape(-1, 1)
    weights[-1] += 3.0
    params = (
        rng.normal(size=(d, h)),
        rng.normal(size=h),
        rng.normal(size=(h, 1)),
        rng.normal(size=1),
    )
    inputs = (x, y, weights, *params)
    saved = [a.copy() for a in inputs]
    actual, gradients = exercise_call(weighted_gradients, x, y, weights, params)
    for before, after in zip(saved, inputs, strict=True):
        np.testing.assert_array_equal(before, after)
    assert actual == pytest.approx(objective(x, y, weights, params), abs=1e-10)
    step = 1e-5
    for p, grad in zip(params, gradients, strict=True):
        assert grad.shape == p.shape
        for index in np.ndindex(p.shape):
            old = p[index]
            p[index] = old + step
            high = objective(x, y, weights, params)
            p[index] = old - step
            low = objective(x, y, weights, params)
            p[index] = old
            assert grad[index] == pytest.approx((high - low) / (2 * step), abs=2e-7)


def test_large_negative_logit_does_not_overflow() -> None:
    params = (np.ones((2, 3)), np.zeros(3), np.zeros((3, 1)), np.array([-1000.0]))
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        loss, gradients = exercise_call(
            weighted_gradients, np.ones((1, 2)), np.ones((1, 1)), np.ones((1, 1)), params
        )
    assert loss == pytest.approx(1000)
    assert gradients[3].item() == pytest.approx(-1)
    assert all(np.isfinite(g).all() for g in gradients)


@pytest.mark.parametrize(
    "weights", [[[0], [0]], [[2], [-1]], [[1], [float("nan")]], [[1], [float("inf")]], [1, 2]]
)
def test_rejects_bad_weight_values_or_broadcast(weights: object) -> None:
    params = (np.ones((1, 2)), np.zeros(2), np.ones((2, 1)), np.zeros(1))
    with pytest.raises(ValueError):  # noqa: PT011 - choice of wording is free
        exercise_call(
            weighted_gradients,
            np.ones((2, 1)),
            np.zeros((2, 1)),
            np.array(weights, dtype=float),
            params,
        )
