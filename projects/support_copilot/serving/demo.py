"""Run a local CPU baseline over HTTP using only invented tickets."""

from __future__ import annotations

import importlib
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from projects.document_intelligence_lab.contracts import normalize_document

from .api import LABELS, Predict, body, create_app, digest, measure, verify_stage


def baseline(texts: list[str], labels: list[int], seed: int) -> Predict:
    model = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=300, random_state=seed))
    model.fit(texts, labels)

    def predict(text: str) -> tuple[int, float]:
        probabilities = model.predict_proba([normalize_document(text)])[0]
        index = probabilities.argmax()
        return int(model.classes_[index]), float(probabilities[index])

    return predict


def toy_model() -> tuple[Predict, str]:
    rows: list[dict[str, Any]] = importlib.import_module(
        "labs.02_huggingface_models.local_fixture"
    ).rows()
    predict = baseline(
        [normalize_document(row["instruction"]) for row in rows],
        [LABELS.index(row["intent"]) for row in rows],
        17,
    )
    return predict, digest(["demo-only", rows, 17])


def main() -> None:
    predict, version = toy_model()
    probes = {"t1": "  DELETE my profile ", "t2": "change my name", "t3": "register"}
    expected = {key: body(*predict(text), version) for key, text in probes.items()}
    stage = measure(create_app(predict, version), probes)
    verify_stage(stage, expected)
    print("DEMO ONLY. CPU, synthetic, three HTTP requests.", stage)


if __name__ == "__main__":
    main()
