"""Rebuild common-support sufficient statistics. Requires Phase 1 private scratch."""

from pathlib import Path
import hashlib, json, os, sys, subprocess
import numpy as np, pandas as pd

B = Path(__file__).resolve().parents[1]
A = B.parent / "phase_01_audit"
L = B / "logs"
C = Path("/tmp/sst-samples")
H = Path(os.environ.get("H", "/tmp/h"))
assert (
    subprocess.check_output(
        ["git", "-C", str(H), "rev-parse", "HEAD"], text=True
    ).strip()
    == "99aaaec4fee5c34b41f60ef784875830dbf44a1a"
)
sys.path.insert(0, str(H))
from src.validation import frozen_means
from src.models.seasonal import seasonal_design

rows = []
for folder, files in [
    (
        A,
        list(A.glob("*.csv")) + list(A.glob("*.md")) + list((A / "logs").glob("*.csv")),
    ),
    (B.parents[1] / "paper", list((B.parents[1] / "paper").glob("*"))),
    (
        H / "paper/submission",
        [H / "paper/submission" / k for k in ("manuscript_en.md", "supplement_en.md")],
    ),
    (C, [C / "cube.npz", C / "grid.npz", C / "daily2023.pkl", C / "daily2026.pkl"]),
]:
    for p in sorted(files):
        data = p.read_bytes()
        if p.suffix == ".csv":
            n = len(pd.read_csv(p, low_memory=False))
        elif p.suffix in (".txt", ".md"):
            n = len(data.decode().splitlines())
        elif p.suffix == ".npz":
            with np.load(p) as z:
                n = sum(z[k].size for k in z)
        else:
            n = len(pd.read_pickle(p))
        rows.append(
            [
                folder.name + "/" + str(p.relative_to(folder)),
                n,
                len(data),
                hashlib.sha256(data).hexdigest(),
            ]
        )
pd.DataFrame(rows, columns=["input", "rows_lines_or_values", "bytes", "sha256"]).to_csv(
    L / "inputs.csv", index=False
)
print("inputs", len(rows))
for name in ["CLAIM_EVIDENCE_MATRIX", "ISSUE_TRACKER"]:
    df = pd.read_csv(A / (name + ".csv"))
    print(name, df["Status" if name.startswith("C") else "Priority"].value_counts())
q = np.load(C / "cube.npz")
d = pd.DatetimeIndex(q["d"])
use = d.year >= 2023
dates = d[use]
sea = q["a"]
v = q["v"][use].astype(float)
w = q["w"]
assert v.shape == (1339, 651) and np.isclose(w.sum(), 1)
f = json.loads((H / "paper/validation/frozen_protocol.json").read_text())
yy, xx = np.meshgrid(f["spatial_mask"]["lat"], f["spatial_mask"]["lon"], indexing="ij")
assert np.allclose(np.cos(np.radians(yy[sea])) / np.cos(np.radians(yy[sea])).sum(), w)
rss = np.full_like(v, np.nan)
manifest = (
    pd.read_csv(A / "DATA_MANIFEST.csv", dtype=str)
    .query("product=='AMSR2'")
    .set_index("date")
)
for i, date in enumerate(dates):
    p = C / (str(date.date()) + ".npz")
    assert (
        hashlib.sha256(p.read_bytes()).hexdigest()
        == manifest.loc[str(date.date()), "historical_hash"]
    )
    with np.load(p) as z:
        assert np.array_equal(z["lat"], yy[:, 0]) and np.array_equal(z["lon"], xx[0])
        y = z["SST"][1, sea]
        t = z["time"][1, sea]
        m = (y >= -3) & (y <= 35) & (t >= 0) & (t < 24)
        for k in ["land", "coast", "sea_ice", "noobs"]:
            m &= z[k + "_mask"][1, sea] == 0
        if m.sum() >= 20:
            rss[i, m] = y[m]
valid = np.isfinite(rss)
wt = valid * w
cover = wt.sum(1)
ok = cover > 0
wt /= np.where(ok, cover, 1)[:, None]
s = pd.Series(q["s"], index=d)
z = np.load(C / "grid.npz")
daily = []
# Same training-only calendar field as Phase 1 grid anomaly persistence.
X = seasonal_design(d, d[0], 3, False)
train = d.year < 2020
clim = X[use] @ np.linalg.lstsq(X[train], q["v"][train], rcond=None)[0]
fields = dict(date=dates.values, O=v, A=rss, lat=yy[sea], lon=xx[sea], w=w)
for h in [1, 7, 30]:
    pred = {
        name: z[f"{h}_{k}"].astype(float)
        for name, k in zip(
            ["AP", "EOF", "VAR", "Tree", "Selected", "RegionalAP"],
            [
                "grid_anomaly_persistence",
                "eof_ar_increments",
                "eof_var_ridge",
                "eof_extra_trees",
                "frozen_selected_projection",
                "frozen_anomaly_projection",
            ],
        )
    }
    pred["Clim"] = clim
    for model, key in [
        ("AR1", "ar_harmonic_trend"),
        ("Ridge", "ridge_harmonic_trend"),
    ]:
        config = {**f, "selected_methods": {str(h): key}}
        reg = frozen_means(s, config, h)[key]
        pred[model] = (
            q["v"][np.where(use)[0] - h] + (reg - s.shift(h))[use].to_numpy()[:, None]
        )
    assert np.allclose(
        pred["Selected"], pred["Ridge" if h == 1 else "AR1"], atol=3e-6, rtol=0
    )
    out = pd.DataFrame(dict(date=dates, h=h, cover=cover, n=valid.sum(1)))

    def avg(x):
        return np.where(ok, (np.nan_to_num(x) * wt).sum(1), np.nan)

    for name, p in pred.items():
        assert np.isfinite(p).all()
        out["O_" + name] = avg((p - v) ** 2)
        out["A_" + name] = avg((p - rss) ** 2)
        out["F_" + name] = ((p - v) ** 2) @ w
    for a, b in [("Tree", "EOF"), ("Selected", "RegionalAP"), ("Tree", "AP")]:
        g = pred[b] - pred[a]
        lab = a + b
        out["g2_" + lab] = avg(g * g)
        out["g_" + lab] = avg(g)
        out["shift_" + lab] = 2 * avg(g * (v - rss))
        out["abs_" + lab] = avg(abs(g))
        np.testing.assert_allclose(
            out["A_" + b] - out["A_" + a] - out["O_" + b] + out["O_" + a],
            out["shift_" + lab],
            atol=2e-12,
        )
    out["r2"] = avg((v - rss) ** 2)
    out["bias"] = avg(v - rss)
    daily.append(out)
    if h == 30:
        fields.update(Tree=pred["Tree"], EOF=pred["EOF"])
allrows = pd.concat(daily)
ref = pd.read_csv(
    A / "logs/night_mse.csv", header=[0, 1], index_col=0, parse_dates=True
)
for h in [1, 7, 30]:
    for name, k in zip(
        ["AP", "EOF", "VAR", "Tree"],
        [
            "grid_anomaly_persistence",
            "eof_ar_increments",
            "eof_var_ridge",
            "eof_extra_trees",
        ],
    ):
        x = allrows.query("h==@h").set_index("date")["A_" + name].loc[:"2025"].dropna()
        assert x.index.equals(ref.index)
        np.testing.assert_allclose(x, ref[str(h), k], atol=1e-11, rtol=0)
t = allrows.query('h==30 and date>="2026-01-01"')
print(
    "checked 12024 losses, 2026 O/A/shift",
    [(t[k + "_RegionalAP"] - t[k + "_Selected"]).mean() for k in "OA"],
    t.shift_SelectedRegionalAP.mean(),
)
print("counts", ok[:1096].sum(), ok[1096:].sum())
allrows.to_csv(L / "daily.csv", index=False)
np.savez(C / "phase2_fields.npz", **fields)
