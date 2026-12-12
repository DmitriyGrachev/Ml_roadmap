"""Offline checks with a random local BERT. Real quality belongs to the external study."""

import importlib
from pathlib import Path
from typing import Any

import pytest

from roadmap_tools.exercise import exercise_call

from . import starter
from .api import LABELS


def fixture_model() -> tuple[Any, Any]:
    pytest.importorskip("torch")
    pytest.importorskip("transformers")
    example = importlib.import_module("labs.02_huggingface_models.example")
    model, tokenizer = example.make_local_components(num_labels=4)
    model.config.id2label = dict(enumerate(LABELS))
    model.config.label2id = {name: idx for idx, name in enumerate(LABELS)}
    return model.eval(), tokenizer


@pytest.mark.student_exercise
def test_checkpoint_roundtrip_and_mapping(tmp_path: Path) -> None:
    model, tokenizer = fixture_model()
    model.save_pretrained(tmp_path, safe_serialization=True)
    tokenizer.save_pretrained(tmp_path)
    restored, tokens = exercise_call(starter.load_predictor, tmp_path)
    assert not restored.training
    assert restored.device.type == "cpu"
    assert tokens.get_vocab() == tokenizer.get_vocab()
    assert restored.config.id2label == model.config.id2label
    assert restored.config.label2id == model.config.label2id
    assert restored.state_dict().keys() == model.state_dict().keys()
    for name, value in model.state_dict().items():
        assert value.equal(restored.state_dict()[name])
    # Same dimensions and unchanged tensors, but the wrong action would be shown.
    labels = tuple(reversed(LABELS))
    model.config.id2label = dict(enumerate(labels))
    model.config.label2id = {name: idx for idx, name in enumerate(labels)}
    model.save_pretrained(tmp_path, safe_serialization=True)
    with pytest.raises(ValueError, match="label"):
        starter.load_predictor(tmp_path)


@pytest.mark.student_exercise
def test_normalization_truncation_and_probability() -> None:
    model, tokenizer = fixture_model()
    import torch

    seen: list[tuple[bool, list[list[int]]]] = []

    def observe(module: Any, args: Any, kwargs: Any) -> None:
        seen.append((torch.is_grad_enabled(), kwargs["input_ids"].tolist()))

    for raw, normalized, limit in [
        ("  \uff32\uff25\uff24  ", "red", 5),
        ("Small    BLUE  square triangle circle  ", "small blue square triangle circle", 4),
    ]:
        encoded = tokenizer(
            [normalized], padding=True, truncation=True, max_length=limit, return_tensors="pt"
        )
        with torch.inference_mode():
            scores = model(**encoded).logits.softmax(dim=-1)[0]
        seen.clear()
        handle = model.register_forward_pre_hook(observe, with_kwargs=True)
        try:
            label, prob = exercise_call(
                starter.predict_intent, model, tokenizer, raw, max_length=limit
            )
        finally:
            handle.remove()
        assert seen == [(False, encoded["input_ids"].tolist())]
        assert type(label) is int
        assert label == scores.argmax().item()
        assert type(prob) is float
        assert prob == pytest.approx(scores.max().item(), abs=1e-6)
    with pytest.raises(ValueError, match="text"):
        starter.predict_intent(model, tokenizer, "  ", max_length=8)
