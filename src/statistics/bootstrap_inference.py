"""Paired calendar resampling. Preserve missing rows and the whole model vector."""

import numpy as np


def draws(n, b, N, seed, method="circular"):
    """Integer calendar positions (N,n). draws(100,10,200,7). Stationary approximation only."""
    if not 1 <= b < n or N < 1:
        raise ValueError("block")
    rng = np.random.default_rng(seed)
    if method == "stationary":
        a = rng.integers(n, size=(N, n))
        restart = rng.random((N, n)) < 1 / b
        for i in range(1, n):
            a[:, i] = np.where(restart[:, i], a[:, i], (a[:, i - 1] + 1) % n)
        return a
    if method not in ("moving", "circular"):
        raise ValueError("method")
    start = rng.integers(
        n if method == "circular" else n - b + 1, size=(N, (n + b - 1) // b)
    )
    return ((start[:, :, None] + np.arange(b)) % n).reshape(N, -1)[:, :n]


def means(x, idx):
    """Joint means over complete dates. means([[1],[3]],[[0,1]]) gives [[2]]."""
    x = np.asarray(x, float)
    ok = np.isfinite(x).all(1)
    counts = np.zeros((len(idx), len(x)), float)
    np.add.at(counts, (np.arange(len(idx))[:, None], idx), 1)
    n = counts @ ok
    if n.min() == 0:
        raise ValueError("empty replicate")
    return counts[:, ok] @ x[ok] / n[:, None]


def hac(x, b):
    """Bartlett sandwich SE of a ratio mean, with NaNs for missing dates. hac([1,2,3],1)."""
    x = np.asarray(x, float)
    if not 0 <= b < len(x) or np.isfinite(x).sum() < 2:
        raise ValueError("support")
    z = np.nan_to_num(x - np.nanmean(x)) / np.isfinite(x).sum()
    v = z @ z + 2 * sum((1 - j / (b + 1)) * (z[j:] @ z[:-j]) for j in range(1, b + 1))
    return np.sqrt(max(v, 0.0))
