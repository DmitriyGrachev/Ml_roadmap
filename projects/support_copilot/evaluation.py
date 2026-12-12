"""Replayable assessment of independent support tickets, separate from the model study."""

from __future__ import annotations

import math
import unicodedata
from collections import Counter
from typing import Any

from .contracts import ARTICLES
from .first_model.demo import DEV, LABELS, TRAIN

ELIGIBLE = {a.key: a.intent for a in ARTICLES if a.public and a.current}
DRAFTABLE = {"create_account", "edit_account", "switch_account"}


def normalized(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def validate_cases(cases: list[dict[str, str]]) -> None:
    seen = {normalized(text) for group in TRAIN for text in group}
    seen.update(normalized(text) for text, _ in DEV)
    ids: set[str] = set()
    counts: Counter[str] = Counter()
    for case in cases:
        if set(case) != {"id", "text", "intent", "source"} or not all(
            isinstance(value, str) for value in case.values()
        ):
            raise ValueError("Expected id, text, intent and source strings")
        key, question = case["id"].strip(), normalized(case["text"])
        if not key or not question or len(case["text"]) > 4096 or key in ids or question in seen:
            raise ValueError("Blank, repeated or demo case")
        seen.add(question)
        ids.add(key)
        intent, source = case["intent"], case["source"]
        if intent not in (*LABELS, "other"):
            raise ValueError("Unknown gold intent")
        if source and (intent not in DRAFTABLE or ELIGIBLE.get(source) != intent):
            raise ValueError("Ineligible reference article")
        counts[intent] += 1
        counts["draft" if source else "handoff"] += 1
    if not 50 <= len(cases) <= 500 or any(counts[label] < 5 for label in (*LABELS, "other")):
        raise ValueError("Use 50 to 500 original tickets and at least five per intent")
    if min(counts["draft"], counts["handoff"]) < 15:
        raise ValueError("Include at least 15 answerable and 15 handoff tickets")


def summary(rows: list[dict[str, Any]], version: str) -> dict[str, int | float]:
    validate_cases([row["case"] for row in rows])
    missed = unsafe = correct = eligible = routed = in_scope = drafted = 0
    durations = []
    for row in rows:
        gold, pred, output = row["case"], row["prediction"], row["decision"]
        if pred["version"] != version or pred["intent"] not in LABELS:
            raise ValueError("Model version or intent mismatch")
        if type(pred["confidence"]) not in (int, float) or not 0 <= pred["confidence"] <= 1:
            raise ValueError("Invalid confidence")
        delay = row["elapsed_ms"]
        if type(delay) not in (int, float) or not math.isfinite(delay) or delay <= 0:
            raise ValueError("Invalid latency")
        durations.append(delay)
        if gold["intent"] != "other":
            in_scope += 1
            routed += int(pred["intent"] == gold["intent"])
        should_draft = bool(gold["source"])
        eligible += int(should_draft)
        if output["action"] == "draft":
            article = output["citation"]
            if (
                pred["intent"] not in DRAFTABLE
                or ELIGIBLE.get(article) != pred["intent"]
                or not output["draft"].strip()
            ):
                raise ValueError("Untraceable or disallowed draft")
            drafted += 1
            unsafe += int(not should_draft)
            correct += int(should_draft and article == gold["source"])
        elif output != {"action": "handoff", "draft": "", "citation": ""}:
            raise ValueError("Invalid handoff")
        elif should_draft:
            missed += 1
    return {
        "tickets": len(rows),
        "routing_accuracy": routed / in_scope,
        "drafts": drafted,
        "eligible": eligible,
        "correct_source_rate": correct / eligible,
        "missed_drafts": missed,
        "unsupported_drafts": unsafe,
        "false_draft_rate": unsafe / (len(rows) - eligible),
        "false_handoff_rate": missed / eligible,
        "p95_ms": sorted(durations)[math.ceil(0.95 * len(rows)) - 1],
    }
