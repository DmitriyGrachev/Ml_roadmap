"""Offline preflight and replay for the learner's own RAG experiment."""

from __future__ import annotations

import argparse
import json
import unicodedata
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .. import evidence
from .. import runtime as rt


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def validate_cohort(cases: list[dict[str, Any]]) -> None:
    """Check observable coverage. Humans still judge semantic duplicates and intent."""
    rt.validate_cases(cases)
    chunks = {chunk.chunk_id: chunk for chunk in rt.teacher_chunks()}
    if not 50 <= len(cases) <= 1000 - len(chunks):
        raise ValueError("use at least 50 cases and at most 1000 texts including chunks")
    queries = {normalize(row["query"]) for row in rt.teacher_cases()}
    families: dict[str, str] = {}
    kinds = {"answerable", "missing", "ambiguous", "acl", "stale"}
    for row in cases:
        query = normalize(row["query"])
        if query in queries:
            raise ValueError("use unique independent questions")
        queries.add(query)
        family = row.get("family")
        if not isinstance(family, str) or not normalize(family):
            raise ValueError("identify one family per intent or shared template")
        if families.setdefault(normalize(family), row["split"]) != row["split"]:
            raise ValueError("keep a family in one split")
        kind = row["kind"]
        if kind not in kinds or row["should_abstain"] != (kind != "answerable"):
            raise ValueError("kind and refusal label disagree")
        revoked = set(row["revoked_ids"])
        stale = set(row["stale_ids"])
        if not revoked | stale <= chunks.keys():
            raise ValueError("use known corpus IDs for access and revision changes")
        if (kind == "acl" and not revoked) or (kind == "stale" and not stale):
            raise ValueError("exercise the specified access or revision change")
        targets, answers = set(row["relevant_ids"]), row["expected_answers"]
        if kind == "answerable":
            eligible = {key for key, chunk in chunks.items() if chunk.access == "public"}
            if not targets or not targets <= eligible - revoked - stale:
                raise ValueError("positive cases require accessible evidence")
            if not answers or any(
                not normalize(answer)
                or not any(normalize(answer) in normalize(chunks[key].text) for key in targets)
                for answer in answers
            ):
                raise ValueError("quote short gold answers from relevant chunks")
        elif targets or answers:
            raise ValueError("a refusal has no eligible gold answer or target")

    for split in ("dev", "holdout"):
        rows = [row for row in cases if row["split"] == split]
        counts = Counter(row["kind"] for row in rows)
        if (
            len(rows) < 20
            or counts["answerable"] < 8
            or any(counts[kind] < 2 for kind in kinds - {"answerable"})
        ):
            raise ValueError(f"{split} needs >=20 cases, >=8 positives and >=2 per refusal type")
        if len({item for row in rows for item in row["relevant_ids"]}) < 2:
            raise ValueError("include at least two distinct accessible targets per split")


def replay(report: dict[str, Any]) -> None:
    """Verify threshold selection, binding to the retrieved scores and all decision counts."""
    annotations, rows = report["annotations"], report["cases"]
    validate_cohort(annotations)
    dev = [case for case in annotations if case["split"] == "dev"]
    scores = report["tuning"]["top_scores"]
    if not isinstance(scores, dict):
        raise ValueError("expected pre-cutoff cosine by dev case")
    expected = rt.calibration(dev, scores)
    if expected != report["tuning"] or report["config"] != asdict(
        rt.Config(min_score=expected["selected"])
    ):
        raise ValueError("recompute dev-only tuning and freeze the selected policy")
    for row in rows:
        if row["split"] == "dev":
            best = scores[row["case_id"]]
            expected_top = best if best is not None and best >= expected["selected"] else None
            if (row["scores"][0] if row["scores"] else None) != expected_top:
                raise ValueError("recorded dev ranking must match the selected cutoff")
    if report["decisions"] != rt.decision_report(annotations, rows):
        raise ValueError("recompute both decision matrices against the always-abstain baseline")


def validate_submission(root: Path) -> None:
    """Consume the exact paired receipts already required by the smaller lab."""
    evidence.validate_submission(root)
    try:
        for name in ("cls.json", "masked_mean.json"):
            replay(json.loads((root / name).read_text(encoding="utf-8")))
        review = json.loads((root / "review.json").read_text(encoding="utf-8"))
        for key in ("baseline_tradeoff", "family_split", "error_costs"):
            if not isinstance(review[key], str) or len(review[key].strip()) < 40:
                raise ValueError(f"explain {key} in the independent review")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"incomplete balanced RAG review: {exc}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    validate_cohort(cases)
    print(f"Preflight passed for {len(cases)} cases. SHA-256: {rt.digest(cases)}")


if __name__ == "__main__":
    main()
