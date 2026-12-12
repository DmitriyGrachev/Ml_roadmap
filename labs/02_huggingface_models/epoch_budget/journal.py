"""Attach this recorder to your own training loop. It has no test-data parameter."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from importlib import import_module
from pathlib import Path
from typing import Any

from . import starter
from .evidence import LAB, PROTOCOL, replay


class Journal:
    def __init__(
        self, train: Mapping[str, int], validation: Mapping[str, int], *, batch_size: int, seed: int
    ):
        if train.keys() & validation.keys():
            raise ValueError("overlapping train and validation")
        self.train = dict(train)
        self.validation = dict(validation)
        self.batch_size = batch_size
        self.seed = seed
        self.steps = starter.plan_steps(len(train), batch_size)
        self.batches: list[list[str]] = []
        self.observations: list[dict[str, Any]] = []
        self.pending = False

    def update(self, row_ids: Sequence[str]) -> bool:
        """Call immediately after a successful optimizer step."""
        if self.pending or len(self.batches) >= self.steps[-1]:
            raise ValueError("record the missing validation or finish this run")
        self.batches.append(list(row_ids))
        self.pending = len(self.batches) in self.steps
        return self.pending

    def evaluate(self, predictions: Mapping[str, int]) -> float:
        """Receive argmax per validation ID in any order, never include test."""
        if not self.pending or predictions.keys() != self.validation.keys():
            raise ValueError("expected one prediction per validation ID at a planned step")
        ordered = [predictions[key] for key in self.validation]
        _, score = PROTOCOL.metrics(list(self.validation.values()), ordered)
        visits, distinct = starter.count_exposure(list(self.train), self.batches, self.batch_size)
        self.observations.append(
            {
                "step": len(self.batches),
                "visits": visits,
                "distinct": distinct,
                "predictions": ordered,
                "macro_f1": score,
            }
        )
        self.pending = False
        return float(score)

    def finish(self, path: Path, *, analysis: str) -> int:
        """Record a decision before looking at test. Never overwrite an earlier run."""
        if self.pending or len(self.batches) != self.steps[-1] or not analysis.strip():
            raise ValueError("finish all planned validations and explain the choice")
        scores = {row["step"]: row["macro_f1"] for row in self.observations}
        decision = starter.select_checkpoint(scores)
        manifest = import_module(LAB + ".download").resource_manifest()
        report = {
            "seed": self.seed,
            "model_revision": manifest["model"]["revision"],
            "dataset_revision": manifest["dataset"]["revision"],
            "batch_size": self.batch_size,
            "train_ids": list(self.train),
            "validation_ids": list(self.validation),
            "batches": self.batches,
            "observations": self.observations,
            "selected_step": decision,
            "analysis": analysis,
        }
        replay(report, self.train | self.validation)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False, allow_nan=False)
        return decision
