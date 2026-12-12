import math

import pytest

from .demo import run_demo


def test_short_last_batch_counted_and_validation_not_in_train() -> None:
    torch = pytest.importorskip("torch", reason="Install group training")
    pytest.importorskip("transformers", reason="Install group training")
    threads = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        trace = run_demo()
    finally:
        torch.set_num_threads(threads)
    assert [(r["step"], r["visits"], r["distinct"]) for r in trace] == [
        (2, 8, 8),
        (3, 10, 10),
        (6, 20, 10),
    ]
    assert all(r["validation_accuracy"] in {0, 0.25, 0.5, 0.75, 1.0} for r in trace)
    assert all(math.isfinite(r["validation_loss"]) and r["validation_loss"] > 0 for r in trace)
    assert trace[0]["validation_loss"] != trace[-1]["validation_loss"]
