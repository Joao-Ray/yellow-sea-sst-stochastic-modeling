"""Recompute the nine tests plus the post hoc pair without the historical checkout."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

L = Path(__file__).resolve().parents[1] / "logs"


def holm(p):
    order = np.argsort(p)
    seq = np.asarray(p)[order] * np.arange(len(p), 0, -1)
    return np.minimum(1, np.maximum.accumulate(seq))[np.argsort(order)]


def test_historical_adjustments():
    rows = pd.read_csv(L / "holm.csv")
    assert len(rows) == 138
    for _, g in rows.groupby(["stage", "block"]):
        assert len(g) == g["size"].iloc[0]
        np.testing.assert_allclose(holm(g.raw), g.reported, atol=1e-14, rtol=0)


@pytest.mark.parametrize("block", [30, 60])
def test_calendar_bootstrap(block):
    x = pd.read_csv(L / "night_mse.csv", header=[0, 1], index_col=0, parse_dates=True)
    assert x.shape == (1002, 12) and x.notna().all().all() and x.index.is_unique
    x = x.asfreq("D")
    n = len(x)
    starts = np.random.default_rng(20261010).integers(0, n, (1999, (n+block-1)//block))
    idx = ((starts[:, :, None] + np.arange(block)) % n).reshape(1999, -1)[:, :n]
    table = pd.read_csv(L / "inference2023.csv").query(
        "domain == 'source' and bootstrap_block_days == @block"
    )
    assert len(table) == 9
    raw = []
    direct = pd.read_csv(L / "direct_inference.csv").query(
        "base == 'eof_ar_increments' and block == @block"
    )
    assert len(direct) == 1
    for row in [*table.itertuples(), *direct.itertuples()]:
        h, model = str(getattr(row, "h", 30)), getattr(row, "model", "eof_extra_trees")
        a, b = x[h, model].to_numpy(), x[h, row.base].to_numpy()
        delta = b - a
        mean = np.nanmean(delta)
        av = np.nanmean(a[idx], axis=1)
        bv = np.nanmean(b[idx], axis=1)
        quantiles = np.quantile(1 - np.sqrt(av / bv), [.025, .975])
        np.testing.assert_allclose(quantiles, [row.skill_ci_lower, row.skill_ci_upper],
                                   rtol=0, atol=1e-12)
        null = np.nanmean((delta - mean)[idx], axis=1)
        p = (1 + np.count_nonzero(abs(null) >= abs(mean))) / 2000
        assert p == pytest.approx(row.p_bootstrap_two_sided, abs=1e-13)
        raw.append(p)
    np.testing.assert_allclose(holm(raw[:9]), table.holm, atol=1e-14, rtol=0)
