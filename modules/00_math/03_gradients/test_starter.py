import math

import numpy as np
import pytest

from roadmap_tools.exercise import exercise_call

from .starter import Array, central_gradient, loss_gradient

pytestmark = pytest.mark.student_exercise


def test_bias_and_reduction() -> None:
    x = np.array([[2.0], [1.0], [0.0]])
    loss, grad = exercise_call(loss_gradient, x, np.array([1.0, 1.0, 0.0]), np.zeros(2))
    assert loss == pytest.approx(math.log(2))
    assert grad.shape == (2,)
    np.testing.assert_allclose(grad, [-0.5, -1 / 6])


def test_large_logits_are_finite_without_clipping() -> None:
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        loss, grad = exercise_call(
            loss_gradient,
            np.array([[1000.0], [-1000.0]]),
            np.array([0.0, 1.0]),
            np.array([1.0, 0.0]),
        )
    assert loss == pytest.approx(1000)
    np.testing.assert_allclose(grad, [1000, 0], atol=1e-10)


def test_reference_loss_on_unseen_batch() -> None:
    x = np.array([[1.0, 2.0], [-2.0, 2.0], [0.0, -0.5], [3.0, 4.0]])
    y = np.array([1.0, 0.0, 1.0, 0.0])
    theta = np.array([0.3, -0.1, 0.7])
    originals = [v.copy() for v in (x, y, theta)]

    def objective(t: Array) -> float:
        signs = 1.0 - 2 * y
        return float(np.mean(np.log1p(np.exp(signs * (x @ t[:-1] + t[-1])))))

    loss, grad = exercise_call(loss_gradient, x, y, theta)
    for actual, expected in zip((x, y, theta), originals, strict=True):
        np.testing.assert_array_equal(actual, expected)
    assert loss == pytest.approx(objective(theta))
    h = 1e-5
    numeric = [(objective(theta + d) - objective(theta - d)) / (2 * h) for d in h * np.eye(3)]
    np.testing.assert_allclose(grad, numeric, atol=1e-8)


def test_generic_checker_uses_two_probes_per_coordinate() -> None:
    theta = np.array([1.0, -2.0, 0.3])
    original = theta.copy()
    probes: list[Array] = []

    def other_objective(v: Array) -> float:
        probes.append(v.copy())
        return float(v[0] * v[1] + v[1] ** 2 + np.sin(v[2]))

    h = 1e-4
    grad = exercise_call(central_gradient, other_objective, theta, h)
    np.testing.assert_array_equal(theta, original)
    assert len(probes) == 6
    for direction in np.vstack([np.eye(3), -np.eye(3)]):
        assert any(
            np.allclose(probe, theta + h * direction, rtol=0, atol=1e-12) for probe in probes
        )
    np.testing.assert_allclose(grad, [-2, -3, np.cos(0.3)], rtol=0, atol=1e-8)


@pytest.mark.parametrize("h", [0.0, -0.1, np.nan, np.inf])
def test_bad_step(h: float) -> None:
    with pytest.raises(ValueError, match=r"."):
        exercise_call(central_gradient, lambda _: 0.0, np.zeros(1), h)


@pytest.mark.parametrize("bad", [np.array([]), np.zeros((2, 1)), np.array([np.nan])])
def test_bad_point(bad: Array) -> None:
    with pytest.raises(ValueError, match=r"."):
        exercise_call(central_gradient, lambda _: 0.0, bad)


@pytest.mark.parametrize(
    ("x", "y", "theta"),
    [
        (np.ones(2), np.ones(2), np.zeros(2)),
        (np.empty((0, 1)), np.zeros(0), np.zeros(2)),
        (np.ones((2, 0)), np.ones(2), np.zeros(1)),
        (np.eye(2), np.zeros((2, 1)), np.zeros(3)),
        (np.eye(2), np.zeros(2), np.zeros(2)),
        (np.eye(2), np.zeros(1), np.zeros(3)),
        (np.eye(2), np.array([1.0, 0.2]), np.zeros(3)),
        (np.eye(2), np.ones(2), np.full(3, np.nan)),
        (np.array([[np.inf]]), np.ones(1), np.zeros(2)),
    ],
)
def test_invalid_training_arrays(x: Array, y: Array, theta: Array) -> None:
    with pytest.raises(ValueError, match=r"."):
        exercise_call(loss_gradient, x, y, theta)
