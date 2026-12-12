from math import exp

import pytest

from .demo import examples


def test_most_likely_model_also_minimizes_average_loss() -> None:
    rows = examples()
    assert [row[0] for row in rows] == [0.1, 0.25, 0.5]
    assert max(rows, key=lambda row: row[1]) == min(rows, key=lambda row: row[2]) == rows[1]
    assert rows[1][2] == pytest.approx(0.562335145)
    for _, likelihood, loss, excess in rows:
        assert exp(-4 * loss) == pytest.approx(likelihood)
        assert excess == pytest.approx(loss - rows[1][2])
