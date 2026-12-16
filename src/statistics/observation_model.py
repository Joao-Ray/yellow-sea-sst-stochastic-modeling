"""Finite support Y=HT+b+epsilon. Operators, masks and bias must be supplied."""

import numpy as np


def observe(t, H, b, eps):
    """Return observed vector, e.g. observe([2],[[1]],.1,[0]). No inverse implied."""
    t, H = np.asarray(t, float), np.asarray(H, float)
    if t.ndim != 1 or H.ndim != 2 or H.shape[1] != len(t):
        raise ValueError("operator shape")
    y = H @ t + b + np.asarray(eps)
    if y.shape != (len(H),) or not np.isfinite(y).all():
        raise ValueError("response")
    return y


def weights(w):
    """Normalize nonnegative weights with positive mass, e.g. weights([1,1])."""
    w = np.asarray(w, float)
    if w.ndim != 1 or not np.isfinite(w).all() or w.min(initial=0) < 0 or w.sum() <= 0:
        raise ValueError("weights")
    return w / w.sum()
