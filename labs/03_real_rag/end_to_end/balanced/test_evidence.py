"""Require an independently produced pair of live runs; no network during checking."""

import os
from pathlib import Path

import pytest

from .audit import validate_submission


def test_independent_balanced_rag_evaluation() -> None:
    root = os.environ.get("ROADMAP_RAG_BALANCED_SUBMISSION")
    if not root:
        pytest.xfail("Set ROADMAP_RAG_BALANCED_SUBMISSION to your paired RAG results")
    validate_submission(Path(root))
