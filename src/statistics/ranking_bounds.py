"""Worst-case shift of an affine score and a sharp one-sided moment inequality."""

import numpy as np
from .covariance_models import check_psd


def ellipsoid(q, K, r):
    """Max |q'e| with e=K^(.5)u, norm(u)<=r. Example ellipsoid([1],[[4]],1)."""
    if r < 0:
        raise ValueError("radius")
    q = np.asarray(q, float)
    return r * np.sqrt(max(0, q @ check_psd(K) @ q))


def cantelli(m, v):
    """Upper bound on P(X<=0), given positive mean and variance v. cantelli(2,1)=.2."""
    if v < 0:
        raise ValueError("variance")
    return v / (v + m * m) if m > 0 else 1.0
