"""A local single-worker bench. No model or filesystem parameters come from HTTP."""

from __future__ import annotations

import hashlib
import json
import math
import socket
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from http.client import HTTPConnection
from threading import Thread
from time import perf_counter, sleep
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from projects.document_intelligence_lab.contracts import normalize_document
from projects.external_tabular.evidence import check_equal, json_bytes

LABELS = ("create_account", "delete_account", "edit_account", "switch_account")
Predict = Callable[[str], tuple[int, float]]
HOST = "127.0.0.1"


def digest(value: object) -> str:
    return hashlib.sha256(json_bytes(value)).hexdigest()


class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    text: str = Field(min_length=1, max_length=4096)


def body(label: int, probability: float, version: str) -> dict[str, Any]:
    if type(label) is not int or not 0 <= label < len(LABELS):
        raise ValueError("invalid intent index")
    if type(probability) is not float or not 0.25 - 1e-6 <= probability <= 1:
        raise ValueError("invalid top probability")
    return {
        "label_id": label,
        "intent": LABELS[label],
        "confidence": probability,
        "version": version,
    }


def create_app(predict: Predict, version: str) -> FastAPI:
    app = FastAPI(title="Support Copilot classifier")

    @app.post("/predict")
    def classify(ticket: Ticket) -> dict[str, Any]:
        if not normalize_document(ticket.text):
            raise HTTPException(422, "blank ticket")
        return body(*predict(ticket.text), version)

    return app


@contextmanager
def local_server(app: FastAPI) -> Iterator[int]:
    """Bind before kickoff, wait until healthy, stop on every exit path."""
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        port = sock.getsockname()[1]
        config = uvicorn.Config(app, host=HOST, log_level="error", access_log=False, loop="asyncio")
        server = uvicorn.Server(config)
        worker = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        worker.start()
        deadline = perf_counter() + 10
        try:
            while not server.started:
                if not worker.is_alive() or perf_counter() >= deadline:
                    raise RuntimeError("local API failed to start")
                sleep(0.01)
            yield port
        finally:
            server.should_exit = True
            worker.join(timeout=10)
            if worker.is_alive():
                raise RuntimeError("local API did not stop")


def request(port: int, text: str) -> tuple[dict[str, Any], float]:
    client = HTTPConnection(HOST, port, timeout=15)
    try:
        started = perf_counter()
        client.request(
            "POST", "/predict", json_bytes({"text": text}), {"Content-Type": "application/json"}
        )
        response = client.getresponse()
        data = json.loads(response.read())
        ms = 1000 * (perf_counter() - started)
        if response.status != 200 or not isinstance(data, dict):
            raise ValueError(f"unexpected HTTP status/payload: {response.status}")
        return data, ms
    finally:
        client.close()


def p95(times: list[float]) -> float:
    if not times or not all(type(t) is float and math.isfinite(t) and t > 0 for t in times):
        raise ValueError("expected finite positive latency samples")
    return sorted(times)[math.ceil(len(times) * 0.95) - 1]


def measure(app: FastAPI, probes: dict[str, str]) -> dict[str, Any]:
    with local_server(app) as port:
        request(port, "create a new profile")
        requests: list[dict[str, Any]] = []
        for row_id, text in probes.items():
            reply, latency = request(port, text)
            requests.append({"id": row_id, "body": reply, "ms": latency})
    return {"requests": requests, "p95_ms": p95([r["ms"] for r in requests])}


def verify_stage(stage: dict[str, Any], expected: dict[str, dict[str, Any]]) -> None:
    requests = stage["requests"]
    check_equal([r["id"] for r in requests], list(expected), "probe IDs/order")
    for row in requests:
        reference = expected[row["id"]]
        reply = row["body"]
        confidence = reply["confidence"]
        if type(confidence) is not float or not 0.25 - 1e-6 <= confidence <= 1:
            raise ValueError("invalid probability")
        if not math.isclose(confidence, reference["confidence"], abs_tol=1e-6):
            raise ValueError("offline vs HTTP probability")
        check_equal(reply, {**reference, "confidence": confidence}, "offline vs HTTP")
    check_equal(stage["p95_ms"], p95([r["ms"] for r in requests]), "p95")
