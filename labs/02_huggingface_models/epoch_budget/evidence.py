"""Check a learner's MiniLM development log against the pinned Bitext source."""

from __future__ import annotations

import csv
import hashlib
import math
import unicodedata
from collections import Counter
from importlib import import_module
from pathlib import Path
from typing import Any

LAB = "labs.02_huggingface_models"
PROTOCOL = import_module(LAB + ".protocol")


def replay(report: dict[str, Any], source: dict[str, int]) -> None:
    """Verify one trajectory from raw minibatch IDs and validation predictions."""
    train = report["train_ids"]
    dev = report["validation_ids"]
    if not isinstance(train, list) or not isinstance(dev, list):
        raise ValueError("two ID lists required")
    if len(train) <= 0 or len(set(train + dev)) != len(train) + len(dev):
        raise ValueError("duplicate or overlapping IDs")
    if not set(train + dev) <= source.keys():
        raise ValueError("unknown source row")
    gold = [source[i] for i in dev]
    if set(gold) != set(range(4)) or {source[i] for i in train} != set(range(4)):
        raise ValueError("every intent must appear in both splits")
    batch_size = report["batch_size"]
    if type(batch_size) is not int or batch_size <= 0:
        raise ValueError("invalid batch size")
    # Derive batch lengths from a pass over indices, including its tail.
    sizes = [len(train[i : i + batch_size]) for i in range(0, len(train), batch_size)]
    schedule = sorted({20, len(sizes), 2 * len(sizes)})
    batches = report["batches"]
    points = report["observations"]
    if len(batches) != schedule[-1] or [row["step"] for row in points] != schedule:
        raise ValueError("incomplete or unexpected schedule")
    visits: list[str] = []
    scores: dict[int, float] = {}
    for step, batch in enumerate(batches, start=1):
        offset = (step - 1) % len(sizes)
        if not isinstance(batch, list) or len(batch) != sizes[offset]:
            raise ValueError("wrong batch shape")
        visits.extend(batch)
        if offset == len(sizes) - 1 and Counter(visits[-len(train) :]) != Counter(train):
            raise ValueError("epoch must contain each training ID exactly once")
        if step not in schedule:
            continue
        row = points[len(scores)]
        if set(row) != {"step", "visits", "distinct", "predictions", "macro_f1"}:
            raise ValueError("unexpected observation fields")
        if row["visits"] != len(visits) or row["distinct"] != len(set(visits)):
            raise ValueError("reported exposure differs from observed IDs")
        _, score = PROTOCOL.metrics(gold, row["predictions"])
        if type(row["macro_f1"]) not in (int, float) or not math.isclose(
            score, row["macro_f1"], rel_tol=0, abs_tol=1e-8
        ):
            raise ValueError("macro-F1 differs from validation predictions")
        scores[step] = score
    remaining = len(visits) % len(train)
    if not set(visits) <= set(train) or (remaining and len(set(visits[-remaining:])) != remaining):
        raise ValueError("invalid partial pass")
    if report["selected_step"] != max(scores, key=scores.__getitem__):
        raise ValueError("selection differs from earliest best validation checkpoint")


def validate_submission(path: Path, cache: Path) -> None:
    report = PROTOCOL.read_object(path)
    if set(report) != {
        "model_revision",
        "dataset_revision",
        "batch_size",
        "seed",
        "train_ids",
        "validation_ids",
        "batches",
        "observations",
        "selected_step",
        "analysis",
    }:
        raise ValueError("submit only development data and required metadata")
    if not isinstance(report["analysis"], str) or not report["analysis"].strip():
        raise ValueError("own analysis required")
    if type(report["seed"]) is not int or report["seed"] < 0:
        raise ValueError("invalid seed")
    manifest = import_module(LAB + ".download").verify_cache(cache)
    for name in ("model", "dataset"):
        if report[name + "_revision"] != manifest[name]["revision"]:
            raise ValueError("unexpected resource revision")
    spec = manifest["dataset"]
    source: dict[str, int] = {}
    with (cache / spec["directory"] / spec["files"][0]["filename"]).open(
        encoding="utf-8", newline=""
    ) as stream:
        for record in csv.DictReader(stream):
            if record["intent"] not in spec["labels"] or record["category"] != "ACCOUNT":
                continue
            text = " ".join(unicodedata.normalize("NFKC", record["instruction"]).casefold().split())
            key = hashlib.sha256(text.encode()).hexdigest()
            label = spec["labels"].index(record["intent"])
            if source.setdefault(key, label) != label:
                raise ValueError("conflicting source labels")
    replay(report, source)
    for split, size in (("train_ids", 64), ("validation_ids", 16)):
        if Counter(source[i] for i in report[split]) != dict.fromkeys(range(4), size):
            raise ValueError("expected 64 train and 16 validation examples per intent")
