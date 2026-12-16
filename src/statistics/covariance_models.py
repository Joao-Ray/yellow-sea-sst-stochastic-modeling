"""PSD kernels for Euclidean (including chord) distances. Not arbitrary geodesic matrices."""

import numpy as np


def check_psd(K):
    """Validate symmetric PSD up to eigensolver rounding. check_psd([[1]])."""
    K = np.asarray(K, float)
    if (
        K.ndim != 2
        or len(K) == 0
        or len(K) != K.shape[1]
        or not np.isfinite(K).all()
        or not np.allclose(K, K.T, rtol=1e-12, atol=0)
    ):
        raise ValueError("square symmetric")
    if min(np.diag(K)) < 0 or np.linalg.eigvalsh(K)[0] < -1e-11 * np.max(abs(K)):
        raise ValueError("not PSD")
    return K


def kernel(d, scale, family="exp"):
    """Unit spatial correlation, scale>0. kernel([0,1],2,'matern32')."""
    if scale <= 0 or np.any(np.asarray(d) < 0):
        raise ValueError("distance/scale")
    r = np.asarray(d) / scale
    if family == "exp":
        return np.exp(-r)
    if family == "gauss":
        return np.exp(-r * r)
    if family == "matern32":
        return (1 + np.sqrt(3) * r) * np.exp(-np.sqrt(3) * r)
    raise ValueError("unknown kernel")


def space_time(d, lag, terms):
    """Mixture sum c K_s rho^lag. Example space_time(0,1,[(1,20,.8,'exp')]). Integer lags."""
    lag = np.asarray(lag)
    if np.any(lag < 0) or np.any(lag % 1):
        raise ValueError("lags")
    v = 0.0
    for c, l, r, f in terms:
        if c < 0 or not 0 <= r <= 1:
            raise ValueError("component")
        v = v + c * kernel(d, l, f) * r**lag
    return v
