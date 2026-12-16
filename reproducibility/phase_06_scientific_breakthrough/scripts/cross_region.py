"""Phase 5 rules transferred to two locked geographic tiles."""

import json
from common import *
from acquire import TILES
from numcodecs import Blosc
import netCDF4 as nc
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from statsmodels.stats.multitest import multipletests
from src.statistics.bootstrap_inference import draws
from src.statistics.partial_identification import lens, tie_radius

dates = pd.date_range("2019-01-01", "2025-12-31")
train = dates.year < 2022
test = dates.year >= 2023
phi = 2 * np.pi * dates.dayofyear.to_numpy() / 365.25


def features(y, scaled, age):
    mu = y[train].mean(0) if scaled else 0
    sd = y[train].std(0) if scaled else 1
    z = (y - mu) / sd
    a = np.stack(
        [np.roll(z, l + age, axis=0) for l in [30, 37, 60]]
        + [np.broadcast_to(f(phi)[:, None], y.shape) for f in [np.sin, np.cos]],
        axis=2,
    )
    a[: 60 + age] = np.nan
    return z, a, mu, sd


def fit(y, scale, age):
    z, x, *_ = features(y, scale, age)
    use = train & (np.arange(len(y)) >= 76)
    x = x[use].reshape(-1, 5)
    a = z[use].ravel()
    k = np.linspace(0, len(a) - 1, min(20000, len(a)), dtype=int)
    return [
        m.fit(x[k], a[k])
        for m in [
            Ridge(alpha=1),
            ExtraTreesRegressor(
                n_estimators=64,
                min_samples_leaf=20,
                max_features=1.0,
                random_state=41602,
            ),
        ]
    ]


def load_tile(region, box):
    west, east, south, north = box
    fields = []
    for y in range(2019, 2026):
        with nc.Dataset(CACHE / f"{region}{y}.nc") as a:
            yds = pd.to_datetime(
                [str(d) for d in nc.num2date(a["time"][:], a["time"].units)]
            )
            assert yds.equals(dates[dates.year == y])
            v = np.ma.filled(a["sst"][:], np.nan)
            lat, lon = np.meshgrid(a["lat"][:].data, a["lon"][:].data, indexing="ij")
            if y == 2019:
                mask = (
                    (lat >= south)
                    & (lat <= north)
                    & (lon >= west)
                    & (lon <= east)
                    & np.isfinite(v[0])
                )
                ys, xs = lat[mask], lon[mask]
            np.testing.assert_array_equal(lat[mask], ys)
            np.testing.assert_array_equal(lon[mask], xs)
            fields.append(v[:, mask])
    return np.vstack(fields), ys, xs


def load_alt(lat, lon):
    meta = json.loads((PHASE3_CACHE / "ostdata.meta").read_text())["metadata"]

    def decode(k, path):
        m = meta[k + "/.zarray"]
        a = meta[k + "/.zattrs"]
        z = (
            np.frombuffer(Blosc().decode(path.read_bytes()), dtype=m["dtype"])
            .reshape(m["chunks"])
            .astype(float)
        )
        if m["fill_value"] is not None:
            z[z == m["fill_value"]] = np.nan
        return z * a.get("scale_factor", 1) + a.get("add_offset", 0)

    ts = np.concatenate(
        [decode("time", PHASE3_CACHE / f"ost_time_{i}") for i in [0, 1]]
    )[: meta["time/.zarray"]["shape"][0]]
    ts = pd.to_datetime(ts, unit="s", origin="1981-01-01").normalize()
    coord = [decode(k, PHASE3_CACHE / f"ost_{k}_0") for k in ["latitude", "longitude"]]
    iy = np.abs(coord[0][:, None] - lat).argmin(0)
    ix = np.abs(coord[1][:, None] - lon).argmin(0)
    index = ts.get_indexer(dates[test])
    assert (index // 2970 == 5).all()
    result = np.full((sum(test), len(lat)), np.nan)
    for a, b in set(zip(iy // 16, ix // 16)):
        p = CACHE / f"ost_5.{a}.{b}"
        if p.exists():
            k = "analysed_sst"
            choose = (iy // 16 == a) & (ix // 16 == b)
            result[:, choose] = (
                decode(k, p)[index % 2970][:, iy[choose] % 16, ix[choose] % 16] - 273.15
            )
    return result


source = np.load(SAMPLE / "cube.npz")
mask = (source["d"] >= dates[0]) & (source["d"] <= dates[-1])
np.testing.assert_array_equal(source["d"][mask], dates.values)
yellow = source["v"][mask].astype(float)
out = []
data = []
I = draws(sum(test), 60, 4999, 41602)
for age in [0, 16]:
    direct, scaled = [fit(yellow, s, age) for s in [False, True]]
    for region, box in TILES.items():
        try:
            y, ys, xs = load_tile(region, box)
        except (OSError, AssertionError) as e:
            print("Incomplete tile", region, repr(e))
            continue
        alt = load_alt(ys, xs)
        for mode, mods in [
            ("direct", direct),
            ("scaled", scaled),
            ("local", fit(y, True, age)),
        ]:
            _, x, mu, sd = features(y, mode != "direct", age)
            base, tree = [
                m.predict(x[test].reshape(-1, 5)).reshape(y[test].shape) * sd + mu
                for m in mods
            ]
            for source_name, s in [("full", y[test]), ("paired", alt)]:
                common = np.isfinite(s)
                if not common.any():
                    print("No alt aligned", region, mode)
                    continue
                w = np.cos(np.deg2rad(ys)) * common
                yy = y[test]
                u, v = regional((base - yy) ** 2, w), regional((tree - yy) ** 2, w)
                d = u - v
                da = regional((base - s) ** 2 - (tree - s) ** 2, w)
                dist = np.sqrt(np.nanmean(regional((yy - s) ** 2, w)))
                G = np.sqrt(np.nanmean(regional((base - tree) ** 2, w)))
                p0, p1 = np.nanmean(d), np.nanmean(da)
                interval = np.nanquantile(np.nanmean(d[I], 1), [0.025, 0.975])
                p = (
                    1 + sum(abs(np.nanmean(d[I], 1) - np.nanmean(d[I])) >= abs(p0))
                ) / 5000.0
                if dist > 0:
                    lo, hi = lens(p0, p1, G, dist, *([0.55 * dist] * 2))
                    tie = tie_radius(p0, p1, G, dist)
                else:
                    lo = hi = tie = np.nan
                for day, b, a, pair in zip(dates[test], d, da, common.sum(1)):
                    data.append(
                        dict(
                            region=region,
                            mode=mode,
                            age=age,
                            support=source_name,
                            date=day.date(),
                            D=b,
                            D_alt=a,
                            n_cells=pair,
                        )
                    )
                out.append(
                    dict(
                        region=region,
                        mode=mode,
                        age=age,
                        support=source_name,
                        D=p0,
                        D_alt=p1,
                        cells=len(ys),
                        days=np.isfinite(d).sum(),
                        coverage=common.mean(),
                        rmse_ridge=np.sqrt(np.nanmean(u)),
                        rmse_tree=np.sqrt(np.nanmean(v)),
                        lo=interval[0],
                        hi=interval[1],
                        p=p,
                        G=G,
                        R=dist,
                        r_min=dist / 2,
                        r_tie=tie,
                        bound_lo=lo,
                        bound_hi=hi,
                    )
                )
x = pd.DataFrame(out)
testrows = x.query("age==0 and support=='full' and mode=='direct'").index
x.loc[testrows, "p_holm"] = (
    multipletests(x.p.loc[testrows], method="holm")[1] if len(testrows) == 2 else np.nan
)
save(x, "cross_region")
save(data, "region_daily")
