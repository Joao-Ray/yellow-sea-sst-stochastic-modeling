"""Single-step simultaneous intervals and projected rank bounds. Requires joint bootstrap validity."""

import numpy as np


def bands(point, rep, alpha=0.05):
    """Max absolute standardized error across all supplied contrasts. Example bands([0],[[1],[-1]])."""
    rep = np.asarray(rep, float)
    se = rep.std(axis=0, ddof=1)
    if not np.isfinite(se).all() or np.any(se <= 0) or not 0 < alpha < 1:
        raise ValueError("degenerate contrast")
    q = np.quantile(np.max(abs((rep - point) / se), axis=1), 1 - alpha, method="higher")
    return point - q * se, point + q * se, q


def rank_set(lo, hi):
    """Bounds from matrices for loss[j]-loss[i]. Example rank_set([[0,1],[-1,0]],[[0,1],[-1,0]])."""
    lo, hi = np.array(lo), np.array(hi)
    if lo.shape != hi.shape or np.any(lo > hi):
        raise ValueError("bounds")
    return 1 + (hi < 0).sum(1), len(lo) - (lo > 0).sum(1)
