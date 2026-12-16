"""Joint rank summaries from common replicates. Best rank is 1. Exact ties split mass."""

import numpy as np
from scipy.stats import rankdata, kendalltau


def ranks(loss):
    """Return mass[model,rank], mean midrank and entropy in nats. ranks([[1,1,2]])."""
    x = np.asarray(loss, float)
    if x.ndim != 2 or not x.size or not np.isfinite(x).all():
        raise ValueError("loss matrix")
    lo = rankdata(x, axis=1, method="min")
    hi = rankdata(x, axis=1, method="max")
    p = np.array(
        [
            (((lo <= i) & (hi >= i)) / (hi - lo + 1)).mean(0)
            for i in range(1, x.shape[1] + 1)
        ]
    ).T
    return p, p @ np.arange(1, len(p) + 1), -(p * np.log(np.where(p > 0, p, 1))).sum(1)


def flips(x, y):
    """Strict flip matrix on synchronized draws. flips([[1,2]],[[2,1]])."""
    x, y = np.asarray(x), np.asarray(y)
    if (
        x.shape != y.shape
        or x.ndim != 2
        or not (np.isfinite(x).all() and np.isfinite(y).all())
    ):
        raise ValueError("pairing")
    diff = lambda z: np.sign(z[:, :, None] - z[:, None, :])
    return (diff(x) * diff(y) < 0).mean(0)


def concordance(x, y):
    """Kendall tau-b and Spearman for two loss vectors. Undefined for constants."""
    return kendalltau(x, y).statistic, np.corrcoef(rankdata(x), rankdata(y))[0, 1]
