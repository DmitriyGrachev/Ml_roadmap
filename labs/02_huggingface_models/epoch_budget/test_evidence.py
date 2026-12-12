import json
from pathlib import Path
from typing import Any

import pytest

from . import starter
from .evidence import replay, validate_submission
from .journal import Journal


def sample() -> tuple[dict[str, Any], dict[str, int]]:
    train = [str(i) for i in range(41)]
    dev = ["a", "b", "c", "d"]
    labels = {key: i % 4 for i, key in enumerate(train)}
    labels.update({key: i for i, key in enumerate(dev)})
    points = [
        {
            "step": step,
            "visits": count,
            "distinct": min(41, count),
            "predictions": [0, 1, 2, 3],
            "macro_f1": 1.0,
        }
        for step, count in [(20, 40), (21, 41), (42, 82)]
    ]
    report = {
        "train_ids": train,
        "validation_ids": dev,
        "batch_size": 2,
        "batches": [train[i : i + 2] for i in range(0, 41, 2)] * 2,
        "observations": points,
        "selected_step": 20,
    }
    return report, labels


def test_replay_measures_tail_and_tie() -> None:
    replay(*sample())


@pytest.mark.parametrize("error", ["repeat", "overlap", "count", "predictions", "later", "tail"])
def test_misreported_budget_fails(error: str) -> None:
    report, labels = sample()
    match error:
        case "repeat":
            report["batches"][0] = ["2", "3"]
        case "overlap":
            report["validation_ids"][0] = "0"
        case "count":
            report["observations"][1]["visits"] = 42
        case "predictions":
            report["observations"][1]["predictions"][0] = 1
        case "later":
            report["selected_step"] = 42
        case "tail":
            report["batches"][20] = ["40", "0"]
    with pytest.raises(ValueError, match=r"epoch|overlapping|exposure|macro-F1|earliest|shape"):
        replay(report, labels)


def test_journal_requires_planned_validations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    report, labels = sample()
    monkeypatch.setattr(starter, "plan_steps", lambda _n, _b: (20, 21, 42))
    expected = iter([(40, 40), (41, 41), (82, 41)])
    monkeypatch.setattr(starter, "count_exposure", lambda *_args: next(expected))
    monkeypatch.setattr(starter, "select_checkpoint", lambda _scores: 20)
    train = {key: labels[key] for key in report["train_ids"]}
    dev = {key: labels[key] for key in report["validation_ids"]}
    journal = Journal(train, dev, batch_size=2, seed=17)
    path = tmp_path / "report.json"
    with pytest.raises(ValueError, match=r"finish"):
        journal.finish(path, analysis="premature")
    for batch in report["batches"]:
        if journal.update(batch):
            with pytest.raises(ValueError, match=r"missing validation"):
                journal.update(batch)
            with pytest.raises(ValueError, match=r"validation ID"):
                journal.evaluate(dev | {"test": 0})
            assert journal.evaluate(dict(reversed(list(dev.items())))) == 1
    assert journal.finish(path, analysis="tie") == 20
    replay(json.loads(path.read_text(encoding="utf-8")), labels)
    with pytest.raises(FileExistsError):
        journal.finish(path, analysis="overwrite")


def test_learner_pretrained_validation_log() -> None:
    root = Path(__file__).resolve().parents[3]
    path = root / "artifacts/epoch-budget/report.json"
    if not path.is_file():
        pytest.xfail("Record your own MiniLM train batches and validation predictions")
    validate_submission(path, root / ".cache/roadmap-huggingface")
