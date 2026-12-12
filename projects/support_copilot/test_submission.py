"""Without a real independent run and replay there is no capstone credit."""

import pytest


def test_support_product() -> None:
    from .run import OUTPUT, verify

    if not OUTPUT.is_file():
        pytest.xfail("Run your own Support Copilot study, then write the review")
    verify()
