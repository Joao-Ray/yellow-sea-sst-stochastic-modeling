import numpy as np
from scipy.spatial.distance import cdist
import pytest
from src.statistics.covariance_models import kernel, space_time, check_psd


@pytest.mark.parametrize("f", ["exp", "gauss", "matern32"])
def test_mix(f):
    x = np.random.default_rng(1).normal(size=(40, 2))
    d = cdist(x, x)
    l = abs(np.subtract.outer(np.arange(40) % 4, np.arange(40) % 4))
    K = check_psd(space_time(d, l, [(1, 3, 0.2, f), (2, 1, 0.9, "exp")]))
    assert np.allclose(np.diag(K), 3)
    with pytest.raises(ValueError):
        kernel(d, -1)
    with pytest.raises(ValueError):
        space_time(d, l, [(1, 1, 1.1, f)])
