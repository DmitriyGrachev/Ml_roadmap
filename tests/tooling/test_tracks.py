"""A route composes existing catalog scopes without manufacturing learner credit."""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

import pytest

from roadmap_tools.cli import _main
from roadmap_tools.tracks import TrackError, load_tracks


def repository(tmp_path: Path, required: str = '["first", "second"]') -> Path:
    (tmp_path / "review.md").write_text("# Human review\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Lesson\n", encoding="utf-8")
    tests = tmp_path / "tests"
    tests.mkdir()
    for name in ("one", "two"):
        (tests / f"test_{name}.py").write_text("", encoding="utf-8")
    (tmp_path / "curriculum.toml").write_text(
        '[[items]]\nid="first"\ntitle="First"\nkind="lesson"\n'
        'readme="README.md"\ntests=["tests"]\n'
        '[[items]]\nid="second"\ntitle="Second"\nkind="exercise"\n'
        'readme="README.md"\ntests=["tests/test_two.py"]\n',
        encoding="utf-8",
    )
    (tmp_path / "learning_tracks.toml").write_text(
        f'[[tracks]]\nid="route"\ntitle="Route"\nreview="review.md"\nrequired={required}\n',
        encoding="utf-8",
    )
    return tmp_path


def test_route_keeps_order_and_review_path(tmp_path: Path) -> None:
    track = load_tracks(repository(tmp_path))["route"]
    assert track.required == ("first", "second")
    assert track.review == tmp_path / "review.md"


@pytest.mark.parametrize("required", ['["missing"]', '["first", "first"]', "[]"])
def test_route_rejects_unknown_duplicate_and_empty_requirements(
    tmp_path: Path, required: str
) -> None:
    with pytest.raises(TrackError):
        load_tracks(repository(tmp_path, required))


def test_review_path_cannot_escape_checkout(tmp_path: Path) -> None:
    root = repository(tmp_path)
    path = root / "learning_tracks.toml"
    path.write_text(path.read_text().replace('review="review.md"', 'review="../outside.md"'))
    with pytest.raises(TrackError):
        load_tracks(root)


def test_check_track_preserves_failure_and_does_not_write_progress(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = repository(tmp_path)
    progress = root / "progress.md"
    progress.write_text("- [ ] first\n", encoding="utf-8")
    commands: list[list[str]] = []

    def failed(command: Sequence[str]) -> int:
        commands.append(list(command))
        return 1

    assert _main(["check-track", "route"], root, failed) == 1
    assert commands == [
        [sys.executable, "-m", "pytest", "-p", "roadmap_tools.strict_check", str(root / "tests")]
    ]
    assert "PASSED" not in capsys.readouterr().out
    assert progress.read_text() == "- [ ] first\n"


def test_technical_pass_still_requires_human_review(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _main(["check-track", "route"], repository(tmp_path), lambda command: 0) == 0
    output = capsys.readouterr().out
    assert "TECHNICAL CHECKS PASSED" in output
    assert "HUMAN REVIEW REQUIRED" in output


def test_track_is_read_only_and_inventory_uses_catalog(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = repository(tmp_path)

    def unexpected(command: object) -> int:
        raise AssertionError(command)

    assert _main(["track", "route"], root, unexpected) == 0
    output = capsys.readouterr().out
    assert output.index("first") < output.index("second")
    assert "review.md" in output
    assert _main(["inventory"], root, unexpected) == 0
    assert "total: 2" in capsys.readouterr().out


def test_registered_routes_put_new_explanations_before_dependent_practice() -> None:
    root = Path(__file__).resolve().parents[2]
    tracks = load_tracks(root)
    for track in tracks.values():
        for before, after in (
            ("python-control-flow", "support-first-model"),
            ("support-first-model", "data-numpy"),
            ("data-numpy", "math-vectors"),
            ("math-vectors", "ml-linear-geometry"),
            ("math-probability", "data-statistics"),
            ("math-gradients", "ml-training-bridge"),
            ("ml-training-bridge", "ml-knn-mechanics"),
            ("ml-training-bridge", "ml-gradient-derivations"),
            ("ml-model-comparison", "backend-fastapi"),
            ("document-external-model-study", "backend-fastapi"),
            ("dl-numpy-mlp", "lab-pytorch"),
            ("lab-pytorch", "dl-optimization"),
            ("dl-optimization", "dl-cnn"),
            ("lab-attention-mechanics", "dl-tiny-transformer"),
            ("dl-tiny-transformer", "dl-quantization"),
            ("lab-huggingface", "lab-epoch-budget"),
            ("lab-epoch-budget", "document-external-model-study"),
            ("production-service-lifecycle", "support-model-serving"),
            ("python-async-lifecycle", "python-bounded-fetch"),
            ("ml-gradient-derivations", "lab-pytorch"),
            ("data-training-stability", "ml-external-tabular"),
            ("lab-huggingface", "document-external-model-study"),
            ("document-external-model-study", "production-service-lifecycle"),
        ):
            assert track.required.index(before) < track.required.index(after), track.identifier
    applied = tracks["applied-ai"].required
    assert applied.index("rag-evaluation") < applied.index("rag-end-to-end-evaluation")


def test_applied_tool_routes_keep_prerequisites_and_specialization_scope() -> None:
    root = Path(__file__).resolve().parents[2]
    tracks = load_tracks(root)
    for track in tracks.values():
        for before, after in (
            ("data-numpy", "data-vectorized-features"),
            ("data-time-split", "data-point-in-time-features"),
            ("ml-model-comparison", "ml-sklearn-selection"),
            ("ml-external-tabular", "ml-experiment-management"),
            ("lab-training-resume", "lab-training-efficiency"),
            ("lab-huggingface", "lab-hf-trainer-workflow"),
            ("lab-hf-trainer-workflow", "document-external-model-study"),
        ):
            assert track.required.index(before) < track.required.index(after), track.identifier
    for key in ("applied-ai", "applied-nlp"):
        required = tracks[key].required
        for before, after in (
            ("document-external-model-study", "lab-token-classification"),
            ("llm-answer-evaluation", "lab-sft-lora"),
            ("rag-retrieval-evaluation", "rag-neural-reranking"),
            ("rag-neural-reranking", "rag-embedding-adaptation"),
            ("production-service-lifecycle", "lab-vllm-measurements"),
            ("rag-end-to-end-evaluation", "rag-balanced-eval"),
            ("rag-balanced-eval", "support-copilot"),
            ("support-model-serving", "support-copilot"),
        ):
            assert required.index(before) < required.index(after), key
    assert not any(key.startswith("agents-") for key in tracks["applied-nlp"].required)
    assert "lab-sft-lora" not in tracks["ml-engineer"].required
    assert "lab-sft-lora" in tracks["applied-nlp"].required


def test_release_eval_follows_service_practice_and_cloud_is_elective() -> None:
    tracks = load_tracks(Path(__file__).resolve().parents[2])
    route = tracks["applied-ai"].required
    assert route.index("production-service-lifecycle") < route.index("document-release-eval")
    assert all("document-cloud-rollback" not in track.required for track in tracks.values())


def test_next_respects_order_manual_marks_and_review(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = repository(tmp_path)
    path = root / "progress.md"
    for content, expected in (
        ("- [ ] second\n- [~] first", "[~] first"),
        ("- [x] first", "Missing checklist entry"),
        ("- [x] first\n- [ ] second", "check second"),
        ("- [x] second\n- [x] first", "HUMAN REVIEW REQUIRED"),
    ):
        path.write_text(content, encoding="utf-8")
        assert _main(["next", "route"], root, lambda command: 1) == 0
        assert expected in capsys.readouterr().out
        assert path.read_text(encoding="utf-8") == content
    path.write_text("- [ ] first\n- [x] first", encoding="utf-8")
    assert _main(["next", "route"], root, lambda command: 1) == 2
    assert _main(["next", "missing"], root, lambda command: 1) == 2
