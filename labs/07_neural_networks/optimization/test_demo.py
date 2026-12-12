from importlib import import_module

import pytest

torch = pytest.importorskip("torch", reason="Install --group training")
demo = import_module("labs.07_neural_networks.optimization.demo")


def test_trial_is_reproducible_and_budget_is_equal() -> None:
    initial_threads = torch.get_num_threads()
    state = torch.get_rng_state()
    a = demo.trial("SGD", epochs=2)
    assert a == demo.trial("SGD", epochs=2)
    for name, layer in [
        ("Momentum", "none"),
        ("Adam", "none"),
        ("AdamW", "batch"),
        ("AdamW", "layer"),
        ("AdamW", "dropout"),
    ]:
        loss, accuracy, steps = demo.trial(name, layer, epochs=2)
        assert steps == a[2] == 20
        assert 0 < loss < 10
        assert 0 <= accuracy <= 1
    assert torch.equal(torch.get_rng_state(), state)
    assert torch.get_num_threads() == initial_threads
