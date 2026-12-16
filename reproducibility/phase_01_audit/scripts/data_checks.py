from core import *
from src.data.download_psl import validate_subset, Region
from src.data.preprocess import regularize_and_fill
from src.independent import quality_mask
from difflib import SequenceMatcher
import re

rows = []
cube0 = np.load(cache / "cube.npz")
m = cube0["a"]
for i in range(200):
    start = pd.Timestamp("2010-01-01") + pd.DateOffset(months=i)
    with xr.open_dataset(cache / str(i)) as ds:
        sub = validate_subset(
            ds,
            start.date(),
            (start + pd.offsets.MonthEnd()).date(),
            Region(31, 42, 117, 128),
        ).load()
        sub.attrs["acquisition_url"] = items[i]["url"]
        path = cache / "subset.nc"
        sub.to_netcdf(path, engine="netcdf4")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        v = sub.sst.values[:, m]
        rows.append(
            [
                i,
                start,
                len(v),
                v.min(),
                v.max(),
                np.isnan(v).sum(),
                sub.attrs["source_version_note"],
                digest,
                digest == items[i]["historical_hash"],
            ]
        )
        if i == 156:
            with xr.open_dataset(cache / "1948") as nc:
                n = nc.sst.squeeze().sel(lat=sub.lat, lon=sub.lon)
                print(
                    "NCEI vs PSL 2023-01-01 max abs",
                    np.nanmax(abs(n.values - sub.sst.values[0])),
                )
z = pd.DataFrame(
    rows, columns="id start days min max missing version sha256 match".split()
)
z.to_csv(L / "sst.csv", index=False)
print(z.version.value_counts(), z.match.sum())
x = pd.Series([1.0, np.nan, 3.0], index=pd.date_range("2001-01-01", periods=3))
a = regularize_and_fill(x)
x.iloc[-1] = 9
print(
    "interpolation future mutation",
    a.sst_celsius.iloc[1],
    regularize_and_fill(x).sst_celsius.iloc[1],
)
y, x = np.meshgrid(f["spatial_mask"]["lat"], f["spatial_mask"]["lon"], indexing="ij")
w = cube0["w"]
grid = []
dates = pd.date_range("2026-01-01", "2026-08-31")
for i, day in enumerate(dates):
    with np.load(cache / (str(day.date()) + ".npz")) as z:
        grid.append(
            [
                np.where(
                    quality_mask(
                        z["SST"][j],
                        z["time"][j],
                        [
                            z[k + "_mask"][j]
                            for k in ["land", "coast", "sea_ice", "noobs"]
                        ],
                        m,
                    )[m],
                    cube0["v"][i - 243].astype(float) - z["SST"][j, m],
                    np.nan,
                )
                for j in [0, 1]
            ]
        )
for j in [0, 1]:
    v = np.array(grid)[:, j]
    n = np.isfinite(v).sum(0)
    ok = np.isfinite(v).sum(1) >= 20
    print(
        "descending" if j else "ascending",
        "all pairs",
        n.sum(),
        "scored pairs",
        np.isfinite(v[ok]).sum(),
    )
    for vv in [v, v[ok]]:
        ms = np.isfinite(vv).sum(0)
        rms = np.sqrt(np.nansum(vv**2, axis=0) / np.maximum(ms, 1))
        print(
            "zero",
            sum(ms == 0),
            "max med thresholds",
            [
                (k, rms[ms >= k].max(), np.median(rms[ms >= k]))
                for k in [1, 10, 30, 120]
            ],
        )
    pd.DataFrame(dict(lat=y[m], lon=x[m], days=ms, rms=np.where(ms > 0, rms, np.nan))).to_csv(
        L / ("night_cells.csv" if j else "afternoon_cells.csv"), index=False
    )
    W = np.isfinite(v[ok]) * w
    W /= W.sum(1)[:, None]
    print(
        "bias RMS",
        np.nansum(v[ok] * W) / ok.sum(),
        np.sqrt(np.nansum(v[ok] ** 2 * W) / ok.sum()),
    )
    if j == 1:
        hist = (
            pd.read_csv(P / "submission/results/product_grid.csv")
            .query("`pass`=='descending'")
            .sort_values(["lat", "lon"])
        )
        print(
            "count mismatches (all/scored)",
            sum(hist.n_days != n),
            sum(hist.n_days != ms),
        )
        print(
            "top cells",
            [(y[m][k], x[m][k], ms[k], rms[k]) for k in np.argsort(-rms)[:2]],
        )
text = next((A.parents[1] / "paper").glob("*.txt")).read_text()
for file in [
    "submission/manuscript_en.md",
    "submission/supplement_en.md",
    "manuscript_zh.md",
]:
    old = (P / file).read_text()
    print(
        file,
        len(old),
        [
            (k, k in old, k in text)
            for k in ["7.62", "20261218", "0.7366", "21.1%", "10.00%"]
        ],
    )
