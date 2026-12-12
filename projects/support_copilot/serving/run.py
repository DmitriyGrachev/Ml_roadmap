"""Replay a verified external experiment, then measure the student API on loopback."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import uvicorn

from projects.document_intelligence_lab.external_model_study.protocol import validate_submission
from projects.external_tabular.evidence import (
    check_equal,
    json_bytes,
    read_json,
    sha256,
    validate_bundle,
)

from . import starter
from .api import HOST, Predict, body, create_app, digest, measure, verify_stage
from .demo import baseline

ROOT = Path(__file__).resolve().parents[3]
STUDY = ROOT / "projects/document_intelligence_lab/external_model_study/submission"
REPORT = ROOT / "generated-reports/support-serving/report.json"
A, B = "tfidf_linear", "adapted_encoder"
STAGES = (A, B, A)


class Release:
    def __init__(self, source: Path) -> None:
        # Validate pretrained identity, tokenizer, source, splits and predictions.
        validate_submission(source)
        bundle = validate_bundle(source, project_id="document-external-model-study")
        self.config = read_json(bundle["files"]["study"])["config"]
        self.manifest = sha256(source / "manifest.json")
        self.checkpoint = source / "adapted"
        self.methods = bundle["evaluation"]["methods"]
        rows = {r["row_id"]: r for r in bundle["data"]["records"]}
        self.study_texts = [row["text"] for row in rows.values()]
        self.probes = {key: rows[key]["text"] for key in bundle["splits"]["test"]}
        self.train = [rows[key] for key in bundle["splits"]["train"]]

    def version(self, method: str) -> str:
        return digest(["support-v1", self.manifest, method])

    def build(self, method: str) -> Predict:
        if method == A:
            return baseline(
                [r["text"] for r in self.train],
                [r["label"] for r in self.train],
                self.config["seed"],
            )
        if method != B:
            raise ValueError("unrecognized classifier")
        model, tokenizer = starter.load_predictor(self.checkpoint)

        def predict(text: str) -> tuple[int, float]:
            return starter.predict_intent(
                model, tokenizer, text, max_length=self.config["max_length"]
            )

        return predict

    def reference(self, method: str) -> dict[str, dict[str, Any]]:
        predict = self.build(method)
        expected = {
            key: body(*predict(text), self.version(method)) for key, text in self.probes.items()
        }
        check_equal(
            [x["label_id"] for x in expected.values()],
            self.methods[method]["predictions"],
            "external study vs single-request predictions",
        )
        return expected


def verify(report: dict[str, Any], release: Release) -> None:
    check_equal(report["manifest"], release.manifest, "external study")
    check_equal(report["schema"], "support-serving-v1", "report format")
    check_equal([stage["method"] for stage in report["stages"]], list(STAGES), "A/B/A")
    expected = {name: release.reference(name) for name in (A, B)}
    for stage in report["stages"]:
        verify_stage(stage, expected[stage["method"]])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="serve the adapted model until Ctrl+C")
    args = parser.parse_args()
    if not args.serve and REPORT.exists():
        raise FileExistsError(f"Archive the previous report before repeating: {REPORT}")
    release = Release(STUDY)
    if args.serve:
        app = create_app(release.build(B), release.version(B))
        uvicorn.run(app, host=HOST, port=8765, access_log=False)
        return
    stages = []
    for method in STAGES:
        app = create_app(release.build(method), release.version(method))
        stage = measure(app, release.probes)
        stages.append({"method": method, **stage})
        print(method, len(release.probes), "requests, p95 ms", stage["p95_ms"])
    report = {"schema": "support-serving-v1", "manifest": release.manifest, "stages": stages}
    verify(report, release)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("xb") as file:
        file.write(json_bytes(report))
    print("Predictions match the study, review required:", REPORT)


if __name__ == "__main__":
    main()
