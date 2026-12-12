import numpy as np

from .demo import trace


def test_arrows_and_reconstruction() -> None:
    result = trace()
    np.testing.assert_allclose(result["parallel"] + result["residual"], [4, 2])
    np.testing.assert_allclose(result["residual"] @ result["parallel"], 0)
    np.testing.assert_allclose(result["by_hand"], [[0, 3], [1, 0]])
    np.testing.assert_allclose(result["gram"], np.diag([1, 9]))
    np.testing.assert_allclose(result["singular_values"], [3, 1])
    np.testing.assert_allclose(result["image"], [6, 4])
    np.testing.assert_allclose(result["rank_one_image"], [6, 0])
