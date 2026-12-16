"""Bundle checks, independent of the raw observations and model checkout."""

import numpy as np, pandas as pd
from PIL import Image
from pathlib import Path
from src.statistics.ranking_reversal import reversal
from src.statistics.partial_identification import tie_radius, lens

B = Path(__file__).resolve().parents[1]


def read(k):
    return pd.read_csv(B / "logs" / (k + ".csv"))


x = read("daily")
assert len(x) == 1339 * 3
for row in read("pairs").query("group=='all'").itertuples():
    a, b = {
        "TreeEOF": ("Tree", "EOF"),
        "TreeAP": ("Tree", "AP"),
        "SelectedRegionalAP": ("Selected", "RegionalAP"),
    }[row.pair]
    z = x[
        (x.h == row.h)
        & (x.date.str.startswith("2026") == (row.era == "2026"))
        & (x.n >= 20)
    ]
    assert len(z) == row.n
    d, e = [z[k + "_" + b] - z[k + "_" + a] for k in "OA"]
    np.testing.assert_allclose(e - d, z["shift_" + row.pair], atol=1e-11)
    assert np.isclose(d.mean(), row.O) and np.isclose(e.mean(), row.A)
    assert (d * e < 0).sum() == row.flip_days
    r = tie_radius(row.O, row.A, row.G, row.R)
    l, u = lens(row.O, row.A, row.G, row.R, r, r)
    assert l <= 1e-7 and u >= -1e-7
print("18 paired contrasts, identities, tie radii and counts OK")
for _, g in read("rank").groupby(["era", "product", "h", "block"]):
    P = g[["r" + str(j) for j in range(1, 8)]]
    np.testing.assert_allclose(P.sum(0), 1)
    np.testing.assert_allclose(P.sum(1), 1)
    assert (g.lower <= g.upper).all()
print("24 rank distributions doubly stochastic")
for season in ["DJF", "JJA"]:
    x = pd.read_csv(B / "logs" / ("counts_" + season + ".csv.gz"))
    assert len(x) == 212226 and (x.days >= 0).all()
assert read("spatial_fit").min_eigen.min() > -1e-9
for r in [0.99999999, -0.99999999]:
    print(
        "rho",
        r,
        "numeric",
        reversal([0, 0], [[1, r], [r, 1]]),
        "analytic",
        np.arccos(r) / np.pi,
    )
for p in (B / "figures").glob("*.png"):
    with Image.open(p) as im:
        im.verify()
print("covariance counts, PSD checks and figure decoding OK")
