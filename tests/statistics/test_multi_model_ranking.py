from src.statistics.multi_model_ranking import ranks, flips, concordance
from src.statistics.bootstrap_inference import draws, means, hac
from src.statistics.hypothesis_tests import rank_set, bands
import numpy as np
import pytest


def test_ties():
    p, m, e = ranks([[1, 1, 2], [3, 1, 1]])
    assert np.allclose(p.sum(1), 1) and np.allclose(p.sum(0), 1)
    assert np.allclose(p[0], [0.25, 0.25, 0.5]) and m.sum() == 6 and min(e) > 0
    assert flips([[1, 1]], [[1, 2]]).sum() == 0
    assert np.allclose(concordance([2, 3], [4, 1]), [-1, -1])


@pytest.mark.parametrize("kind", ["moving", "stationary", "circular"])
def test_blocks(kind):
    i = draws(30, 4, 100, 34, kind)
    assert i.shape == (100, 30) and i.min() >= 0 and i.max() < 30
    x = np.arange(30, dtype=float)
    x[3] = np.nan
    assert np.allclose(means(np.c_[x, -x], i)[:, 0], np.nanmean(x[i], 1))
    assert np.array_equal(i, draws(30, 4, 100, 34, kind))
    assert hac(x, 4) > 0


def test_family():
    l, h, q = bands([1, 2], [[0.9, 2.3], [1.1, 1.7]])
    assert q > 0 and min(l) > 0
    a, b = rank_set([[0, 1], [-2, 0]], [[0, 2], [-1, 0]])
    assert np.array_equal(a, b) and list(a) == [1, 2]
