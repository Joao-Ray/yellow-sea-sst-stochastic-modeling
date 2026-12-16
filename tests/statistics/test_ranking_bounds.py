import pytest
from src.statistics.ranking_bounds import ellipsoid, cantelli


def test_null_space():
    assert ellipsoid([1, -1], [[2, 2], [2, 2]], 1) == 0
    assert ellipsoid([3], [[4]], 0.5) == 3


def test_moment():
    assert cantelli(2, 1) == 0.2 and cantelli(-1, 0) == 1
    with pytest.raises(ValueError):
        cantelli(1, -1)
