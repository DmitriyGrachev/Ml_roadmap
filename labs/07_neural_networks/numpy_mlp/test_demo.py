import numpy as np

from .demo import train


def test_xor_real_training_beats_initial_loss() -> None:
    initial, final, prob = train()
    assert final < initial * 0.1
    np.testing.assert_array_equal(prob.ravel() > 0.5, [False, True, True, False])
    assert train(steps=0)[1] == initial
