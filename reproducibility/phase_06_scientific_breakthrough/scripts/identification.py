"""Sharp product-centred interval for a partitioned finite field."""

import numpy as np


def conditional_contrast(margin, separation, radius, mass):
    """State masses are fixed and disjoint, margin is a state conditional mean."""
    margin, separation, radius, mass = [
        np.asarray(v, dtype=float) for v in (margin, separation, radius, mass)
    ]
    if not (margin.shape == separation.shape == radius.shape == mass.shape):
        raise ValueError("state vectors must align")
    if (
        not np.isfinite([margin, separation, radius, mass]).all()
        or min(np.min(v) for v in (separation, radius, mass)) < 0
        or not np.isclose(mass.sum(), 1.0)
    ):
        raise ValueError("state weights or bounds")
    center = mass @ margin
    half = 2 * (mass * separation) @ radius
    return center - half, center + half


def contrast_estimable(operator, direction, tol=1e-10):
    """Distance from target direction to the rows of a known linear operator."""
    matrix = np.asarray(operator, float)
    vector = np.asarray(direction, float)
    z = np.linalg.lstsq(matrix.T, vector, rcond=None)[0]
    residual = np.linalg.norm(matrix.T @ z - vector)
    return residual <= tol * max(1.0, np.linalg.norm(vector)), residual
