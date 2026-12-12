import pytest

from .demo import trace


@pytest.mark.parametrize(("rate", "loss"), [(0.05, 1.0), (0.1, 0.0), (0.5, 64.0)])
def test_step_size_matters(rate: float, loss: float) -> None:
    result = trace(rate)
    assert result["before"] == 4.0
    assert result["dw"] == -8.0
    assert result["db"] == -4.0
    assert result["dw"] == pytest.approx(result["numerical_dw"])
    assert result["db"] == pytest.approx(result["numerical_db"])
    assert result["after"] == pytest.approx(loss)
