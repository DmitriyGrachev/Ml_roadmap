from importlib import import_module

import pytest

from roadmap_tools.exercise import exercise_call

torch = pytest.importorskip("torch", reason="Install --group training")
starter = import_module("labs.07_neural_networks.cnn.starter")


@pytest.mark.parametrize(("batch", "classes"), [(1, 2), (5, 10), (3, 7)])
def test_architecture_and_gradient_flow(batch: int, classes: int) -> None:
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(11)
        model = exercise_call(starter.build_classifier, classes)
        nn = torch.nn
        convs = [m for m in model.modules() if isinstance(m, nn.Conv2d)]
        assert [(m.in_channels, m.out_channels) for m in convs] == [(1, 8), (8, 16)]
        assert all(m.kernel_size == (3, 3) and m.padding == (1, 1) for m in convs)
        assert sum(isinstance(m, nn.MaxPool2d) for m in model.modules()) == 2
        assert sum(isinstance(m, nn.ReLU) for m in model.modules()) == 2
        assert not any(isinstance(m, (nn.Softmax, nn.LogSoftmax)) for m in model.modules())
        (head,) = [m for m in model.modules() if isinstance(m, nn.Linear)]
        assert head.in_features == 64
        assert head.out_features == classes
        observed = []
        handle = head.register_forward_hook(lambda m, x, out: observed.append(out.detach().clone()))
        try:
            result = model(torch.rand(batch, 1, 8, 8))
        finally:
            handle.remove()
        assert result.shape == (batch, classes)
        torch.testing.assert_close(result, observed[0])
        nn.CrossEntropyLoss()(result, torch.arange(batch) % classes).backward()
        for layer in [*convs, head]:
            grad = layer.weight.grad
            assert grad is not None
            assert torch.isfinite(grad).all()
            assert grad.abs().sum() > 0


def test_absent_class_asymmetry_and_repetitions() -> None:
    y = torch.tensor([2, 0, 0, 1, 2, 0])
    pred = torch.tensor([1, 1, 1, 0, 2, 1])
    counts = exercise_call(starter.confusion_counts, y, pred, 4)
    expected = torch.tensor([[0, 3, 0, 0], [1, 0, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]])
    torch.testing.assert_close(counts, expected)
    empty = exercise_call(starter.confusion_counts, y[:0], pred[:0], 3)
    torch.testing.assert_close(empty, torch.zeros((3, 3), dtype=torch.long))


@pytest.mark.parametrize(
    ("truth", "pred"), [([-1], [1]), ([1], [3]), ([1], [0, 1]), ([[1]], [1]), ([1.2], [1])]
)
def test_bad_labels(truth: object, pred: object) -> None:
    with pytest.raises(ValueError):  # noqa: PT011 - wording is free
        exercise_call(starter.confusion_counts, torch.tensor(truth), torch.tensor(pred), 3)


def test_one_class_not_supported() -> None:
    with pytest.raises(ValueError):  # noqa: PT011 - wording is free
        exercise_call(starter.build_classifier, 1)
    with pytest.raises(ValueError):  # noqa: PT011 - wording is free
        exercise_call(starter.confusion_counts, torch.tensor([0]), torch.tensor([0]), 1)
