from math import inf, log, log1p

import numpy as np
import pytest
from numpy.typing import NDArray

from roadmap_tools.exercise import exercise_call

from .starter import Vector, fit_counts, information_loss

pytestmark = pytest.mark.student_exercise


@pytest.mark.parametrize(
    "counts",
    [np.array([2, 1, 1]), np.array([3]), np.array([0, 0, 7, 0]), np.array([0, 2, 4, 9, 1])],
)
def test_histogram_agrees_with_expanded_observations(counts: NDArray[np.int64]) -> None:
    before = counts.copy()
    p, mean, variance = exercise_call(fit_counts, counts)
    np.testing.assert_array_equal(counts, before)
    sample = np.repeat(np.arange(len(before)), before)
    assert p.shape == before.shape
    np.testing.assert_allclose(p, before / len(sample))
    assert mean == pytest.approx(sample.mean())
    assert variance == pytest.approx(sample.var())


@pytest.mark.parametrize(
    "counts",
    [np.array([], dtype=int), np.zeros(2, dtype=int), np.array([3, -1]), np.array([[1, 2]])],
)
def test_invalid_histogram(counts: NDArray[np.int64]) -> None:
    with pytest.raises(ValueError, match=r"."):
        exercise_call(fit_counts, counts)


def test_asymmetric_penalty_in_nats() -> None:
    p, q = np.array([0.5, 0.25, 0.25]), np.array([0.125, 0.375, 0.5])
    before = p.copy(), q.copy()
    h, ce, kl = exercise_call(information_loss, p, q)
    np.testing.assert_array_equal(p, before[0])
    np.testing.assert_array_equal(q, before[1])
    assert h == pytest.approx(1.5 * log(2))
    assert ce == pytest.approx(-0.5 * log(0.125) - 0.25 * log(0.375) - 0.25 * log(0.5))
    assert kl == pytest.approx(ce - h)
    _, _, reverse = exercise_call(information_loss, q, p)
    assert reverse == pytest.approx(0.125 * log(0.25) + 0.375 * log(1.5) + 0.5 * log(2))


def test_zeros_are_not_arbitrarily_clipped() -> None:
    p = np.array([0.0, 1.0, 0.0])
    with np.errstate(divide="raise", invalid="raise"):
        assert exercise_call(information_loss, p, p) == pytest.approx((0, 0, 0))
        h, ce, kl = exercise_call(information_loss, p, np.array([0.5, 0.0, 0.5]))
        assert h == pytest.approx(0)
        assert ce == kl == inf
        h, ce, kl = exercise_call(information_loss, p, np.array([1.0, 1e-80, 0.0]))
        assert ce == kl == pytest.approx(80 * log(10))


def test_mixed_support() -> None:
    triple = exercise_call(information_loss, np.array([0.0, 0.5, 0.5]), np.array([0.0, 0.8, 0.2]))
    expected = -0.5 * (log(0.2) + log1p(-0.2))
    assert triple == pytest.approx((log(2), expected, expected - log(2)))


@pytest.mark.parametrize(
    "bad",
    [
        np.array([]),
        np.ones(1),
        np.array([[0.5, 0.5]]),
        np.array([-1.0, 2.0]),
        np.array([0.1, 0.900001]),
        np.array([np.nan, 0.0]),
        np.array([np.inf, 0.0]),
    ],
)
@pytest.mark.parametrize("first", [True, False])
def test_bad_pmf(bad: Vector, first: bool) -> None:
    good = np.array([0.5, 0.5])
    with pytest.raises(ValueError, match=r"."):
        exercise_call(information_loss, *((bad, good) if first else (good, bad)))
