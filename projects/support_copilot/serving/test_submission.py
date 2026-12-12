"""Required replay, no server needed at grading time."""

import pytest

from projects.external_tabular.evidence import read_json

from .run import REPORT, STUDY, Release, verify


@pytest.mark.student_exercise
def test_saved_http_predictions_match_real_external_checkpoint() -> None:
    if not REPORT.is_file():
        pytest.xfail("Run projects.support_copilot.serving.run with a real learner checkpoint")
    verify(read_json(REPORT), Release(STUDY))
