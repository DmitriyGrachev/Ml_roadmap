import numpy as np
import pytest

from roadmap_tools.exercise import exercise_call

from .starter import Matrix, compress_rank_one, project_rows

pytestmark = pytest.mark.student_exercise


@pytest.mark.parametrize("scale", [1.0, -3.0, 0.25])
def test_projection_is_a_line_not_a_ray(scale: float) -> None:
    x = np.array([[2.0, 1.0, 4.0], [0.0, -2.0, -5.0], [0.0, 0.0, 0.0]])
    axis = scale * np.array([1.0, 2.0, 0.0])
    x0, a0 = x.copy(), axis.copy()
    p, r = exercise_call(project_rows, x, axis)
    np.testing.assert_array_equal(x, x0)
    np.testing.assert_array_equal(axis, a0)
    assert p.shape == r.shape == x.shape
    np.testing.assert_allclose(p, np.array([[0.8, 1.6, 0], [-0.8, -1.6, 0], [0, 0, 0]]), atol=1e-12)
    np.testing.assert_allclose(r + p, x, atol=1e-12)
    np.testing.assert_allclose(r @ axis, 0, atol=1e-12)


def test_one_row_stays_two_dimensional() -> None:
    p, r = exercise_call(project_rows, np.array([[-2.0]]), np.array([4.0]))
    assert p.shape == r.shape == (1, 1)
    np.testing.assert_allclose(p, [[-2]])
    np.testing.assert_allclose(r, [[0]])


@pytest.mark.parametrize(
    "x",
    [
        np.array([[1.0, 2.0, 4.0], [3.0, 2.0, -2.0]]).T,
        np.array([[1.0, 2.0], [2.0, 4.0]]),
        np.zeros((2, 4)),
        np.eye(2),
        np.array([[3.0], [-2.0]]),
        np.array([[0.0, 2.0, 0.0], [0.0, 0.0, 1.5]]),
    ],
)
def test_approximation_preserves_shape_and_is_optimal(x: Matrix) -> None:
    before = x.copy()
    approx, error = exercise_call(compress_rank_one, x)
    np.testing.assert_array_equal(x, before)
    assert approx.shape == x.shape
    assert np.linalg.matrix_rank(approx, tol=1e-9) <= 1
    # Compare values without fixing a direction when the first two scales coincide.
    expected = np.linalg.norm(np.linalg.svd(before, compute_uv=False)[1:])
    assert error == pytest.approx(expected, abs=1e-10)
    assert np.linalg.norm(before - approx) == pytest.approx(expected, abs=1e-10)


@pytest.mark.parametrize(
    "axis",
    [np.zeros(2), np.ones((2, 1)), np.ones(3), np.array([np.inf, 1]), np.array([0, np.nan])],
)
def test_bad_direction(axis: Matrix) -> None:
    with pytest.raises(ValueError, match=r"."):
        exercise_call(project_rows, np.eye(2), axis)


@pytest.mark.parametrize(
    "x", [np.ones(2), np.empty((0, 2)), np.empty((2, 0)), np.array([[np.nan]])]
)
@pytest.mark.parametrize("projection", [True, False])
def test_bad_matrix(x: Matrix, projection: bool) -> None:
    if projection:
        with pytest.raises(ValueError, match=r"."):
            exercise_call(project_rows, x, np.ones(x.shape[-1]))
    else:
        with pytest.raises(ValueError, match=r"."):
            exercise_call(compress_rank_one, x)
