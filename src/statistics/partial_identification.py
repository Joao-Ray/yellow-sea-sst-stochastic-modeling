"""Exact projection of two common weighted RMS balls. No coverage probability attached."""

import numpy as np


def lens(d0, d1, G, R, r0, r1):
    """Return min/max D(T) from margins, norm(g), distance and radii. lens(1,-1,1,1,.5,.5).
    Finite data, positive-weight quotient space, fixed predictions. Raises for empty intersection.
    """
    if (
        not np.isfinite([d0, d1, G, R, r0, r1]).all()
        or min(G, R, r0, r1) < 0
        or R > r0 + r1
    ):
        raise ValueError("infeasible")
    if abs(d1 - d0) > 2 * R * G + 1e-11 * max(abs(d0), abs(d1), 2 * R * G):
        raise ValueError("inconsistent")
    if G == 0:
        if d0 != 0 or d1 != 0:
            raise ValueError("identical forecasts")
        return 0.0, 0.0
    if R == 0:
        return d0 - 2 * G * min(r0, r1), d0 + 2 * G * min(r0, r1)
    c = np.clip((d1 - d0) / (2 * G * R), -1, 1)

    def sup(sign):
        # unit direction of increasing sign*D, relative to the center line
        if r0 * r0 + R * R - 2 * r0 * R * c * sign <= r1 * r1:
            return sign * d0 + 2 * G * r0
        if r1 * r1 + R * R + 2 * r1 * R * c * sign <= r0 * r0:
            return sign * d1 + 2 * G * r1
        t = (r0 * r0 - r1 * r1 + R * R) / (2 * R)
        return sign * (d0 + (d1 - d0) * t / R) + 2 * G * np.sqrt(
            max(0, r0 * r0 - t * t) * (1 - c * c)
        )

    return -sup(-1), sup(1)


def tie_radius(d0, d1, G, R):
    """Minimum common RMS budget admitting a tie. Example tie_radius(1,-1,1,1)."""
    lens(d0, d1, G, R, R, R)
    if G == 0:
        return R / 2
    a, b = d0 / (2 * G), d1 / (2 * G)
    length = np.sqrt(max(0, R * R - (a - b) ** 2))
    if length == 0:
        return max(abs(a), abs(b))
    x = np.clip((length**2 + b * b - a * a) / (2 * length), 0, length)
    return max(np.hypot(a, x), np.hypot(b, length - x))


def expected_bounds(d, q, center, halfwidth):
    """Expected D(T)=d+q'b, b in componentwise bias box. Example (1,[2],[0],[.1])."""
    q = np.asarray(q, float)
    if np.any(np.asarray(halfwidth) < 0):
        raise ValueError("width")
    m = d + q @ center
    gap = abs(q) @ halfwidth
    return m - gap, m + gap


def dual_budget(d, dist, G, tie=True):
    """Bracket minimum squared common radius from pairwise distances. Known compatible field moments only.
    dual_budget([1,-1],[[0,1],[1,0]],1). Tiny gap certifies numerical solution, even with duplicate centers.
    """
    from scipy.optimize import minimize
    from .covariance_models import check_psd

    d = np.asarray(d, float)
    R = np.asarray(dist, float)
    n = len(d)
    if (
        not n
        or R.shape != (n, n)
        or np.any(R < 0)
        or not np.allclose(R, R.T)
        or np.any(np.diag(R) != 0)
        or G < 0
    ):
        raise ValueError("distances")
    if G == 0 and np.any(d):
        raise ValueError("identical forecasts")
    H = np.eye(n) - np.ones((n, n)) / n
    normal = d / (2 * G) if G else d
    K = -0.5 * H @ (R**2) @ H
    residual = K - np.outer(H @ normal, H @ normal)
    if np.linalg.eigvalsh(residual)[0] < -1e-10 * max(
        np.max(abs(K)), np.max(normal**2)
    ):
        raise ValueError("incompatible geometry")
    K = check_psd(K)
    matrix = 0.5 * R**2 + (np.outer(normal, normal) if tie else 0.0)
    fit = minimize(
        lambda u: -u @ matrix @ u,
        np.ones(n) / n,
        jac=lambda u: -2 * matrix @ u,
        bounds=[(0, 1)] * n,
        constraints=dict(
            type="eq", fun=lambda u: u.sum() - 1, jac=lambda u: np.ones(n)
        ),
        method="SLSQP",
        options={"ftol": 1e-13},
    )
    if not fit.success:
        raise ArithmeticError(fit.message)
    u = np.maximum(0, fit.x)
    u /= u.sum()
    val = u @ matrix @ u
    return val, val + max(0, 2 * ((matrix @ u).max() - val))


def outer_interval(low, high, r0, r1):
    """Conservative outer interval via 1001 fixed weights. Inputs bound D0,D1,G^2,R^2.
    outer_interval([1,1,1,1],[1,1,1,1],1,1). Empty signals conflict, not a ranking.
    """
    low, high = np.asarray(low), np.asarray(high)
    if np.any(low > high) or min(r0, r1, high[2], high[3]) < 0:
        raise ValueError("invalid bounds")
    u = np.linspace(0, 1, 1001)
    v = 1 - u
    rem = u * r0**2 + v * r1**2 - u * v * max(0, low[3])
    if rem.min() < -1e-12 * max(r0 * r0, r1 * r1):
        return np.nan, np.nan
    spread = 2 * np.sqrt(high[2] * np.maximum(rem, 0))
    a = (u * low[0] + v * low[1] - spread).max()
    b = (u * high[0] + v * high[1] + spread).min()
    return (a, b) if a <= b else (np.nan, np.nan)
