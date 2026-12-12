from importlib import import_module

import pytest

torch = pytest.importorskip("torch", reason="Install --group training")
demo = import_module("labs.07_neural_networks.cnn.demo")


def test_splits_cover_unique_examples_and_all_classes() -> None:
    x, y, fit, dev, test = demo.data()
    assert x.shape == (1797, 1, 8, 8)
    assert 0.0 <= x.min() <= x.max() <= 1.0
    assert torch.equal(torch.cat((fit, dev, test)).sort().values, torch.arange(len(y)))
    for split in (fit, dev, test):
        assert y[split].unique().numel() == 10


def test_dev_experiment_trains_and_omits_final_metrics() -> None:
    report = demo.train(epochs=3)
    history = report["history"]
    assert len(history) == 3
    assert history[-1][1] < history[0][1]
    assert report["best_epoch"] == min(history, key=lambda row: row[1])[0]
    assert "test_accuracy" not in report
    assert "first_errors_id_true_pred" not in report
