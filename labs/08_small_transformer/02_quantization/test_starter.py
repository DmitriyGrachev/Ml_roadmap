from importlib import import_module

import pytest

from roadmap_tools.exercise import exercise_call

torch = pytest.importorskip("torch", reason="Install --group training")
student = import_module(".starter", __package__)


def test_independent_scales_rounding_and_zero_row() -> None:
    w = torch.tensor([[127.0, -0.5, 1.5], [0.0, 0.0, 0.0], [-0.127, 0.003, 0.044]])
    saved = w.clone()
    codes, scale = exercise_call(student.quantize_rows, w)
    torch.testing.assert_close(scale, torch.tensor([[1.0], [1.0], [0.001]]))
    expected = torch.tensor([[127, 0, 2], [0, 0, 0], [-127, 3, 44]], dtype=torch.int8)
    torch.testing.assert_close(codes, expected)
    assert torch.equal(w, saved)


def test_noncontiguous_matrix_stays_within_half_a_step() -> None:
    w = torch.randn((8, 7), generator=torch.Generator().manual_seed(7)).T
    codes, scale = exercise_call(student.quantize_rows, w)
    assert codes.shape == w.shape
    assert scale.shape == (7, 1)
    torch.testing.assert_close(scale.flatten() * 127, w.abs().amax(dim=1))
    assert ((w - codes.float() * scale).abs() <= scale / 2 + 1e-6).all()


@pytest.mark.parametrize(
    "w", [torch.zeros(0, 3), torch.zeros(3), torch.tensor([[torch.nan]]), torch.ones(3, 0)]
)
def test_bad_input_rejected(w: object) -> None:
    with pytest.raises(ValueError):  # noqa: PT011
        exercise_call(student.quantize_rows, w)


def test_deltas_use_valid_tokens_only_and_are_signed() -> None:
    a = torch.tensor([[[0.0, 0.0], [0.0, 4.0]], [[0.0, 2.0], [1.0, 0.0]]])
    b = torch.tensor([[[0.0, 6.0], [1.0, 3.0]], [[4.0, 0.0], [1.0, 0.0]]])
    y = torch.tensor([[1, 1], [-100, 0]])
    delta = b.log_softmax(-1) - a.log_softmax(-1)
    expected = -float(delta[0, 0, 1] + delta[0, 1, 1] + delta[1, 1, 0]) / 3
    for base, trial, sign in ((a, b, 1), (b, a, -1)):
        result = exercise_call(student.compare_outputs, base, trial, y)
        assert result == pytest.approx({"top1_agreement": 2 / 3, "delta_nll": sign * expected})


def test_undefined_metrics_rejected() -> None:
    logits = torch.ones(1, 2, 4)
    with pytest.raises(ValueError):  # noqa: PT011
        exercise_call(student.compare_outputs, logits, logits, torch.full((1, 2), -100))
