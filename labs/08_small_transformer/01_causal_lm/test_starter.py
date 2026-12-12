from importlib import import_module

import pytest

from roadmap_tools.exercise import exercise_call

torch = pytest.importorskip("torch", reason="Install --group training")
student = import_module(".starter", __package__)


@pytest.mark.parametrize("window", [1, 3, 10])
def test_locality_scaling_and_backward(window: int) -> None:
    rng = torch.Generator().manual_seed(7)
    q, k, v = [
        torch.randn(2, 3, 6, 4, generator=rng, dtype=torch.float64, requires_grad=True)
        for _ in range(3)
    ]
    snapshots = [x.detach().clone() for x in (q, k, v)]
    result = exercise_call(student.window_attention, q, k, v, window)
    expected = []
    for t in range(q.shape[-2]):
        valid = slice(max(0, t - window + 1), t + 1)
        current = torch.nn.functional.scaled_dot_product_attention(
            q[:, :, t : t + 1], k[:, :, valid], v[:, :, valid]
        )
        expected.append(current)
    reference = torch.cat(expected, dim=2)
    torch.testing.assert_close(result, reference)
    actual = torch.autograd.grad(result.square().sum(), (q, k, v))
    wanted = torch.autograd.grad(reference.square().sum(), (q, k, v))
    for got, want, old, current in zip(actual, wanted, snapshots, (q, k, v), strict=True):
        torch.testing.assert_close(got, want)
        assert torch.equal(old, current)


def test_zero_window_rejected() -> None:
    x = torch.ones(1, 1, 3, 2)
    with pytest.raises(ValueError):  # noqa: PT011
        exercise_call(student.window_attention, x, x, x, 0)


def test_loss_is_token_weighted_and_padding_has_no_gradient() -> None:
    ids = torch.tensor([[2, 0, 1, 0], [1, 2, 2, 0], [1, 0, 0, 0]])
    logits = torch.linspace(-1, 1, 36, dtype=torch.float64).reshape(3, 4, 3).requires_grad_()
    lengths = torch.tensor([4, 2, 1])
    saved = ids.clone()
    result = exercise_call(student.next_token_loss, logits, ids, lengths)
    scores = logits.log_softmax(-1)
    reference = -(scores[0, 0, 0] + scores[0, 1, 1] + scores[0, 2, 0] + scores[1, 0, 2]) / 4
    torch.testing.assert_close(result, reference)
    torch.testing.assert_close(
        torch.autograd.grad(result, logits)[0], torch.autograd.grad(reference, logits)[0]
    )
    assert torch.equal(ids, saved)


@pytest.mark.parametrize("lengths", [[1, 1], [1, 5], [0, 3]])
def test_invalid_or_empty_supervision(lengths: list[int]) -> None:
    ids = torch.ones(2, 4, dtype=torch.long)
    with pytest.raises(ValueError):  # noqa: PT011
        exercise_call(student.next_token_loss, torch.zeros(2, 4, 3), ids, torch.tensor(lengths))
