from importlib import import_module

import pytest

torch = pytest.importorskip("torch", reason="Install --group training")
demo = import_module(".demo", __package__)


def test_different_suffix_cannot_change_prior_predictions() -> None:
    with torch.random.fork_rng(devices=[]):
        torch.default_generator.manual_seed(19)
        model = demo.Decoder().eval()
    ids, _ = demo.batch(("order: check status.", "order: reset access."))
    logits = model(ids)
    torch.testing.assert_close(logits[0, :7], logits[1, :7])
    assert not torch.allclose(logits[0, 7:], logits[1, 7:])
    with pytest.raises(ValueError, match="context length"):
        model(torch.zeros((2, demo.CONTEXT + 1), dtype=torch.long))


def test_training_reduces_loss_and_generation_respects_prefix() -> None:
    assert not set(demo.TRAIN) & set(demo.DEV)
    threads = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        model, before, after = demo.train(steps=8)
        text = demo.generate(model, "ticket: ", 6)
    finally:
        torch.set_num_threads(threads)
    assert 0 < after < before
    assert text.startswith("ticket: ")
    assert len("ticket: ") < len(text) <= len("ticket: ") + 6
    assert set(text) <= set(demo.ALPHABET)
