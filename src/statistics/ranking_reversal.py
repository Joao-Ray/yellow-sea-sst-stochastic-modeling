"""Strict opposite signs for continuous normal or common-scale t margins, with point masses."""

import numpy as np
from scipy.integrate import quad
from scipy.stats import norm, t
from .covariance_models import check_psd


def reversal(mu, S, df=np.inf):
    """Two locations and 2x2 scale matrix. reversal([0,0],np.eye(2))=.5.
    t scale is not covariance. Independent t scales and non-elliptic mixtures require separate integration.
    """
    S = check_psd(S)
    if S.shape != (2, 2) or len(mu) != 2 or df <= 0 or not np.isfinite(mu).all():
        raise ValueError("law")
    dist = norm if np.isinf(df) else t(df)
    s = np.sqrt(np.diag(S))
    if not s.any():
        return float(min(mu) < 0 < max(mu))
    if not s.all():
        i = s.argmin()
        return 0.0 if mu[i] == 0 else dist.cdf(-np.sign(mu[i]) * mu[1 - i] / s[1 - i])
    a, b = -np.asarray(mu) / s
    r = np.clip(S[0, 1] / s.prod(), -1, 1)
    u, v = dist.cdf([a, b])
    if r == 1:
        return abs(u - v)
    if r == -1:
        return min(u + v, 2 - u - v)

    # Integrate in probability coordinates to avoid missing mass at extreme cutoffs.
    def f(p):
        x = dist.ppf(p)
        z = (b - r * x) / np.sqrt(1 - r * r)
        return (
            norm.cdf(z)
            if np.isinf(df)
            else t.cdf(z * np.sqrt((df + 1) / (df + x * x)), df + 1)
        )

    # Resolve the narrow transition near perfect correlation instead of letting
    # adaptive quadrature integrate a numerically flat conditional probability.
    points = []
    if abs(r) > 0.8:
        mid = b / r
        width = np.sqrt(1 - r * r) / abs(r)
        if np.isfinite(df):
            width *= np.sqrt((df + mid * mid) / (df + 1))
        points = dist.cdf(mid + width * np.array([-32, -8, -2, 0, 2, 8, 32]))
        points = points[(points > 0) & (points < u)]
    joint = quad(f, 0, u, points=points, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    return float(np.clip(u + v - 2 * joint, 0, 1))
