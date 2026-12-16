import numpy as np
import pytest
from src.statistics.loss_decomposition import contrast, weight_change
from src.statistics.observation_model import observe, weights
from src.statistics.ranking_stability import sensitivity, crossing


def test_operator_mask():
    assert np.allclose(observe([1, 3], [[0.5, 0.5]], 0.2, [-0.1]), [2.1])
    with pytest.raises(ValueError):
        weights([1, -1])
    with pytest.raises(ValueError):
        contrast([1], [2], [np.nan], [4], [1])


def test_reversal():
    d, e, x, c = contrast([1], [2], [1], [2], [1])
    assert (d, e, x, c) == (1, -1, -2, 2)
    assert crossing(d, e) == 0.5 and sensitivity(d, x) == 2 / 3
    assert np.isnan(sensitivity(0, 0)) and np.isnan(crossing(0, 3))
    assert contrast([2], [1], [1], [2], [1]) == (-d, -e, -x, c)


def test_weight_change():
    assert weight_change([1, -2], [0, 1], [1, 0]) == (3, 3)


def test_random():
    r = np.random.default_rng(11)
    for i in range(100):
        a, b, y, z = r.normal(size=(4, 21))
        w = r.random(21)
        d, e, x, c = contrast(a, b, y, z, w)
        assert np.isclose(d, weights(w) @ ((b - y) ** 2 - (a - y) ** 2))
        assert np.isclose(e - d, x) and abs(x) <= c + 1e-14
