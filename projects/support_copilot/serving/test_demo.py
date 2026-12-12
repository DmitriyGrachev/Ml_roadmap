"""CPU contract checks that never open a listening port."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from .api import body, create_app, p95, verify_stage
from .demo import toy_model
from .run import A, B, Release, verify


def test_toy_http_contract() -> None:
    predict, version = toy_model()
    with TestClient(create_app(predict, version)) as client:
        response = client.post("/predict", json={"text": "  DELETE my profile "})
        assert response.status_code == 200
        assert response.json() == body(*predict("delete my profile"), version)
        assert response.json()["intent"] == "delete_account"
        for payload in [
            {"text": "x", "version": "B"},
            {"text": 1},
            {"text": "    "},
            {"text": "x" * 4097},
        ]:
            assert client.post("/predict", json=payload).status_code == 422


def test_latency_and_alignment() -> None:
    assert p95([float(i) for i in range(20, 0, -1)]) == 19.0
    for times in [[], [float("nan")], [float("inf")], [0.0], [-4.0]]:
        with pytest.raises(ValueError, match="latency"):
            p95(times)
    reply = body(1, 0.6, "v1")
    stage = {"requests": [{"id": "r", "body": reply, "ms": 5.0}], "p95_ms": 5.0}
    verify_stage(stage, {"r": reply})
    with pytest.raises(ValueError, match="probe"):
        verify_stage(stage, {"other": reply})
    with pytest.raises(ValueError, match="offline"):
        verify_stage(stage, {"r": body(1, 0.6, "v2")})
    verify_stage(stage, {"r": body(1, 0.6000001, "v1")})
    with pytest.raises(ValueError, match="probability"):
        verify_stage(stage, {"r": body(1, 0.65, "v1")})
    with pytest.raises(ValueError, match="p95"):
        verify_stage({**stage, "p95_ms": 6.0}, {"r": reply})


class ToyRelease(Release):
    def __init__(self) -> None:
        self.manifest = "local-test-only"

    def reference(self, method: str) -> dict[str, dict[str, Any]]:
        return {"r": body(2, 0.5, self.version(method))}


def test_must_restore_original_version_even_if_labels_agree() -> None:
    release = ToyRelease()

    def stage(method: str) -> dict[str, Any]:
        row = {"id": "r", "ms": 1.0, "body": release.reference(method)["r"]}
        return {"method": method, "requests": [row], "p95_ms": 1.0}

    report = {
        "schema": "support-serving-v1",
        "manifest": release.manifest,
        "stages": [stage(A), stage(B), stage(A)],
    }
    verify(report, release)
    with pytest.raises(ValueError, match="A/B/A"):
        verify({**report, "stages": [stage(A), stage(B)]}, release)
    with pytest.raises(ValueError, match="offline"):
        verify({**report, "stages": [stage(A), stage(B), {**stage(B), "method": A}]}, release)
