from typing import Any

import pytest

from .evaluation import summary
from .first_model.demo import LABELS


def sample() -> list[dict[str, Any]]:
    rows = []
    for i in range(50):
        intent = (*LABELS, "other")[i % 5]
        key = ("start-v3", "", "edit-v4", "switch-v1", "")[i % 5]
        rows.append(
            {
                "case": {
                    "id": str(i),
                    "text": f"independent sample {i}",
                    "intent": intent,
                    "source": key,
                },
                "prediction": {
                    "intent": intent if intent != "other" else LABELS[0],
                    "confidence": 0.8,
                    "version": "test",
                },
                "decision": {
                    "action": "draft" if key else "handoff",
                    "draft": "Excerpt" if key else "",
                    "citation": key,
                },
                "elapsed_ms": i + 1,
            }
        )
    return rows


def test_recompute_both_error_types_and_latency() -> None:
    rows = sample()
    rows[0]["decision"] = rows[1]["decision"]
    rows[4]["decision"] = rows[5]["decision"]
    result = summary(rows, "test")
    assert result["routing_accuracy"] == 1
    assert result["p95_ms"] == 48
    assert result["false_handoff_rate"] == pytest.approx(1 / 30)
    assert result["correct_source_rate"] == pytest.approx(29 / 30)
    assert result["false_draft_rate"] == pytest.approx(1 / 20)


def test_full_width_copy_of_a_demo_question_is_not_independent() -> None:
    rows = sample()
    rows[0]["case"]["text"] = "\uff23REATE   A NEW  account"
    with pytest.raises(ValueError, match="repeated or demo"):
        summary(rows, "test")


@pytest.mark.parametrize("problem", ["version", "repeat", "source", "latency", "small", "gold"])
def test_reject_invalid_run(problem: str) -> None:
    rows = sample()
    if problem == "version":
        rows[0]["prediction"]["version"] = "wrong"
    elif problem == "repeat":
        rows[1]["case"]["text"] = "   INDEPENDENT   sample 0"
    elif problem == "source":
        rows[2]["decision"]["citation"] = "ops"
    elif problem == "latency":
        rows[0]["elapsed_ms"] = float("nan")
    elif problem == "gold":
        rows[1]["case"]["source"] = "delete-v2"
    else:
        rows.pop()
    with pytest.raises(
        ValueError, match=r"Model|repeated|Untraceable|latency|50 to 500|Ineligible"
    ):
        summary(rows, "test")


def test_real_retrieval_removes_private_and_inactive_content() -> None:
    from .run import retrieve

    texts = retrieve("How do I change my avatar?", "edit_account")
    assert texts[0].key == "avatar-v3"
    assert all(a.current and a.public and a.intent == "edit_account" for a in texts)
    assert len(texts) == 2
    assert retrieve("no such intent", "other") == ()


def test_replay_can_reproduce_timeout_and_actual_text_without_a_server() -> None:
    from .run import replay_provider

    saved = [{"status": "ok", "draft": "draft", "citation": "x"}]
    assert replay_provider(saved)("ticket", ()) == ("draft", "x")
    with pytest.raises(TimeoutError):
        replay_provider([{"status": "timeout"}])("ticket", ())
    with pytest.raises(ValueError, match="recorded attempt"):
        replay_provider([])("ticket", ())
