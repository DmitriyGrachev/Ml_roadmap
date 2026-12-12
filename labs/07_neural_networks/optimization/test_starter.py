from importlib import import_module

import pytest

from roadmap_tools.exercise import exercise_call

torch = pytest.importorskip("torch", reason="Install --group training")
starter = import_module("labs.07_neural_networks.optimization.starter")


@pytest.mark.parametrize(("dev_label", "lr", "best"), [(1, 0.3, 1), (0, 0.3, 3), (0, 0.0, 1)])
def test_restores_weights_and_buffers_and_does_not_train_on_dev(
    dev_label: int, lr: float, best: int
) -> None:
    from torch import Tensor, nn

    class Probe(nn.Module):
        updates: Tensor

        def __init__(self) -> None:
            super().__init__()
            self.weight = nn.Parameter(torch.zeros(2))
            self.register_buffer("updates", torch.zeros((), dtype=torch.int64))

        def forward(self, x: Tensor) -> Tensor:
            assert self.training == bool((x[:, 0] == 1).all())
            assert torch.is_grad_enabled() == self.training
            if self.training:
                self.updates.add_(1)
            return self.weight.expand(len(x), -1)

    model = Probe()
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    steps = []
    opt.register_step_post_hook(lambda *_: steps.append(model.weight.detach().clone()))
    batches = [(torch.ones(n, 1), torch.zeros(n, dtype=torch.long)) for n in (3, 2)]
    dev = (torch.zeros(4, 1), torch.full((4,), dev_label, dtype=torch.long))
    epoch, history = exercise_call(starter.fit_best, model, opt, batches, dev, epochs=3)
    assert epoch == best
    assert len(steps) == 6
    assert len(history) == 3
    w = torch.zeros(2)
    for i, snapshot in enumerate(steps):
        w -= lr * (w.softmax(0) - torch.tensor([1.0, 0.0]))
        torch.testing.assert_close(snapshot, w)
        if i % 2:
            assert history[i // 2] == pytest.approx(-w.log_softmax(0)[dev_label].item())
    torch.testing.assert_close(model.weight, steps[2 * best - 1])
    assert model.updates.item() == 2 * best
    assert not model.training


@pytest.mark.parametrize("cause", ["epochs", "train", "dev"])
def test_empty_inputs_rejected_before_updating(cause: str) -> None:
    model = torch.nn.Linear(1, 2)
    opt = torch.optim.AdamW(model.parameters())
    pair = (torch.ones(2, 1), torch.zeros(2, dtype=torch.long))
    dev = tuple(t[:0] for t in pair) if cause == "dev" else pair
    with pytest.raises(ValueError):  # noqa: PT011 - learner chooses the diagnostic
        exercise_call(
            starter.fit_best,
            model,
            opt,
            [] if cause == "train" else [pair],
            dev,
            epochs=0 if cause == "epochs" else 2,
        )
    assert not opt.state
