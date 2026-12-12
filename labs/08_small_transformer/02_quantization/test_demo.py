from importlib import import_module

import pytest

torch = pytest.importorskip("torch", reason="Install --group training")
demo = import_module(".demo", __package__)


def test_compressed_copy_has_real_integer_buffers_and_preserves_input_model() -> None:
    with torch.random.fork_rng(devices=[]):
        torch.default_generator.manual_seed(19)
        original = demo.lm.Decoder().eval()
    before = {name: x.clone() for name, x in original.state_dict().items()}
    compact = demo.compress(original)
    assert demo.bytes_used(compact) < demo.bytes_used(original)
    assert isinstance(original.qkv, torch.nn.Linear)
    assert compact.qkv.codes.dtype == torch.int8
    assert compact.qkv.scale.dtype == torch.float32
    assert sum(isinstance(m, demo.StoredLinear) for m in compact.modules()) == 5
    with torch.inference_mode():
        x, lengths = demo.lm.batch(demo.lm.DEV)
        logits = compact(x)
        assert torch.isfinite(demo.lm.objective(logits, x, lengths))
        torch.testing.assert_close(logits, original(x), atol=0.07, rtol=0.05)
    assert all(torch.equal(value, before[name]) for name, value in original.state_dict().items())


def test_all_zero_matrix_has_defined_scale() -> None:
    codes, scale = demo.quantize_global(torch.zeros(3, 4))
    assert scale.item() == 1
    assert not codes.any()
