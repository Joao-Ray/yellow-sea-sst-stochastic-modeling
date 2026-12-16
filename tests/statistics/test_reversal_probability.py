from src.statistics.ranking_reversal import reversal
import numpy as np
import pytest


@pytest.mark.parametrize(
    "r", [-1, -0.99999999, -0.9999, -0.4, 0, 0.8, 0.9999, 0.99999999, 1]
)
@pytest.mark.parametrize("df", [3, np.inf])
def test_arccos(r, df):
    assert abs(reversal([0, 0], [[1, r], [r, 1]], df) - np.arccos(r) / np.pi) < 1e-8


def test_degenerate():
    assert reversal([0, 1], np.diag([0, 1])) == 0
    assert reversal([-1, 1], np.zeros((2, 2))) == 1
    assert reversal([-1, 0], np.diag([0, 1])) == 0.5
    assert reversal([0, 0], np.zeros((2, 2))) == 0
    with pytest.raises(ValueError):
        reversal([0, 0], [[1, 2], [2, 1]])
