"""Matched quadratic scores. Inputs must already be aligned, finite and in like units."""

import numpy as np
from .observation_model import weights


def contrast(a, b, y, z, w):
    """D(y),D(z),product shift and CS cap. Example contrast([1],[2],[1],[2],[1])."""
    w = weights(w)
    a, b, y, z = map(lambda x: np.asarray(x, float), (a, b, y, z))
    if any(x.shape != w.shape or not np.isfinite(x).all() for x in (a, b, y, z)):
        raise ValueError("support")
    g = b - a
    d = lambda u: w @ (g * ((b - u) + (a - u)))
    return (
        d(y),
        d(z),
        2 * w @ (g * (y - z)),
        2 * np.sqrt((w @ g**2) * (w @ (y - z) ** 2)),
    )


def weight_change(loss, w, v):
    """Shift and total variation bound for a known full contrast vector, e.g. ([1,-2],[0,1],[1,0])."""
    delta = weights(v) - weights(w)
    return delta @ loss, 0.5 * np.abs(delta).sum() * np.ptp(loss)
