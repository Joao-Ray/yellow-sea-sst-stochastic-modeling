"""Descriptive sensitivity, without assuming a truth product."""

import numpy as np


def sensitivity(d, shift):
    """Bounded anchored OSI = |shift|/(|D|+|shift|), e.g. sensitivity(1,-2). Undefined at joint zero."""
    x, y = abs(float(d)), abs(float(shift))
    return y / (x + y) if x + y else np.nan


def crossing(d, e):
    """Strict interior tie along y to z, e.g. crossing(1,-1)=.5. End ties are excluded."""
    return d / (d - e) if min(d, e) < 0 < max(d, e) else np.nan
