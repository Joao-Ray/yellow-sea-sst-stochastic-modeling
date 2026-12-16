import numpy as np, pandas as pd, json, os, netCDF4 as nc
from pathlib import Path
from numcodecs import Blosc
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from src.statistics.bootstrap_inference import draws
from src.statistics.partial_identification import lens, tie_radius

W = Path(os.environ["W"])
data = Path(os.environ["DATA"])
cfg = json.load(open("CROSS_REGION_PROTOCOL.json"))
days = pd.date_range("2019-01-01", "2025-12-31")


def read(f):
    with nc.Dataset(f) as a:
        t = (
            pd.to_datetime(a["time"][:].data, unit="D", origin="1800-01-01")
            if a["time"].units.startswith("days since 1800")
            else pd.to_datetime(
                [str(v) for v in nc.num2date(a["time"][:], a["time"].units)]
            )
        )
        return (
            t,
            np.array(a["lat"][:]),
            np.array(a["lon"][:]),
            a["sst"][:].astype(float).filled(np.nan),
        )


def yellow(y):
    x = []
    ds = []
    for f in sorted((data / "raw/research").glob(f"oisst-psl-region-{y}*.nc")):
        t, lat, lon, z = read(f)
        ds.extend(t)
        x.append(z)
    assert np.array_equal(ds, pd.date_range(str(y), f"{y}-12-31"))
    return np.vstack(x)


def decode(p, meta, k):
    z = meta[k + "/.zarray"]
    a = meta[k + "/.zattrs"]
    v = (
        np.frombuffer(Blosc().decode(p.read_bytes()), dtype=z["dtype"])
        .reshape(z["chunks"])
        .astype(float)
    )
    if z["fill_value"] is not None:
        v[v == z["fill_value"]] = np.nan
    return v * a.get("scale_factor", 1) + a.get("add_offset", 0)


def ost(lat, lon):
    meta = json.load(open(W / "ostdata.meta"))["metadata"]
    ts = np.concatenate([decode(W / f"ost_time_{j}", meta, "time") for j in [0, 1]])[
        : meta["time/.zarray"]["shape"][0]
    ]
    dt = pd.to_datetime(ts, unit="s", origin="1981-01-01").normalize()
    idx = dt.get_indexer(days[days.year >= 2023])
    assert min(idx) >= 14850 and max(idx) < 17820
    iy = np.rint((lat + 90) / 0.05 - 0.5).astype(int)
    ix = np.rint(((lon + 180) % 360) / 0.05 - 0.5).astype(int)
    out = np.full((len(idx), len(ix)), np.nan)
    for j, i in set(zip(iy // 16, ix // 16)):
        v = decode(W / f"ost_5.{j}.{i}", meta, "analysed_sst")
        k = (iy // 16 == j) & (ix // 16 == i)
        out[:, k] = v[idx - 14850][:, iy[k] % 16, ix[k] % 16] - 273.15
    return out


def tile(name):
    west, east, south, north = cfg["new"][name]
    a = []
    for y in range(2019, 2026):
        dt, lat, lon, v = read(W / f"{name}{y}.nc")
        assert np.array_equal(dt, days[days.year == y])
        yy, xx = np.meshgrid(lat, lon, indexing="ij")
        if y == 2019:
            mask = (
                (yy >= south)
                & (yy < north)
                & (xx >= west)
                & (xx < east)
                & np.isfinite(v[0])
            )
            l = yy[mask]
            o = xx[mask]
        assert np.array_equal(l, yy[mask]) and np.array_equal(o, xx[mask])
        a.append(v[:, mask])
    return np.vstack(a), l, o


def features(z, scaled):
    tr = z[days[: len(z)].year <= 2021]
    mu = tr.mean(0) if scaled else 0.0
    sig = tr.std(0) if scaled else 1.0
    a = (z - mu) / sig
    theta = days[: len(z)].dayofyear.to_numpy() * 2 * np.pi / 365.25
    x = np.stack(
        [np.roll(a, l, axis=0) for l in (30, 37, 60)]
        + [np.broadcast_to(f(theta)[:, None], a.shape) for f in (np.sin, np.cos)],
        axis=2,
    )
    x[:60] = np.nan
    return a, x, mu, sig


def fit(z, scaled):
    a, x, _, _ = features(z, scaled)
    ii = (days[: len(z)].year <= 2021) & (np.arange(len(z)) >= 60)
    X = x[ii].reshape(-1, 5)
    y = a[ii].ravel()
    ix = np.linspace(0, len(y) - 1, min(len(y), 20000), dtype=int)
    return [
        m.fit(X[ix], y[ix])
        for m in [
            Ridge(alpha=1),
            ExtraTreesRegressor(
                n_estimators=64,
                min_samples_leaf=20,
                random_state=41602,
                max_features=1.0,
            ),
        ]
    ]


def test(d):
    idx = draws(len(d), 60, 4999, 41602)
    s = np.nanmean(d[idx], axis=1)
    mu = np.nanmean(d)
    return (1 + sum(abs(s - s.mean()) >= abs(mu))) / 5000, *np.quantile(
        s, [0.025, 0.975]
    )


def evaluate(label, mode, Y, S, B, A, l, o, dates):
    rows = []
    w = np.cos(np.radians(l))
    mask = np.isfinite(Y + S + B + A)
    for support, valid in [("primary", np.isfinite(Y + B + A)), ("joint", mask)]:
        wt = w * valid
        coverage = wt.sum(1) / w.sum()
        wt /= np.where(coverage > 0, wt.sum(1), np.nan)[:, None]

        def mean(v):
            return np.sum(wt * np.nan_to_num(v), 1)

        d = mean((B - Y) ** 2 - (A - Y) ** 2)
        e = mean((B - S) ** 2 - (A - S) ** 2)
        for key, keep in [
            ("all", np.ones(len(d), bool)),
            ("winter", dates.month % 12 < 3),
            ("summer", dates.month % 12 // 3 == 2),
        ] + [(str(y), dates.year == y) for y in (2023, 2024, 2025)]:

            def avg(a):
                return np.nanmean(a[keep])

            if not np.isfinite(d[keep]).any():
                continue
            r = dict(
                region=label,
                mode=mode,
                support=support,
                period=key,
                cells=len(l),
                days=np.isfinite(d[keep]).sum(),
                coverage=avg(coverage),
                D=avg(d),
                rmse_B=np.sqrt(avg(mean((B - Y) ** 2))),
                rmse_A=np.sqrt(avg(mean((A - Y) ** 2))),
            )
            if key == "all":
                r["p"], r["lo"], r["hi"] = test(d)
            if support == "joint":
                G = np.sqrt(avg(mean((B - A) ** 2)))
                R = np.sqrt(avg(mean((Y - S) ** 2)))
                r.update(
                    D2=avg(e),
                    R=R,
                    G=G,
                    shift=avg(e - d),
                    projection=avg(mean((B - A) * (Y - S))) / G,
                    rmin=R / 2,
                    tie=tie_radius(avg(d), avg(e), G, R),
                )
                r["lower"], r["upper"] = lens(avg(d), avg(e), G, R, 0.55 * R, 0.55 * R)
                if key == "all":
                    r["p_shift"], r["lo_shift"], r["hi_shift"] = test(e - d)
            rows.append(r)
    np.savez(
        W / f"cross_{label}_{mode}.npz",
        D=(B - Y) ** 2 - (A - Y) ** 2,
        D2=(B - S) ** 2 - (A - S) ** 2,
        lat=l,
        lon=o,
        Y=Y,
        S=S,
        B=B,
        A=A,
    )
    return rows


def main():
    m = np.load(W / "fields.npz")["m"]
    src = np.vstack([yellow(y)[:, m] for y in range(2019, 2022)])
    fits = [fit(src, k) for k in [False, True]]
    out = []
    for name in cfg["new"]:
        z, l, o = tile(name)
        S = ost(l, o)
        keep = days.year >= 2023
        for i, mode in enumerate(["direct", "scaled", "local"]):
            models = fits[i] if i < 2 else fit(z, True)
            a, x, mu, sig = features(z, i != 0)
            B, A = [
                mod.predict(x[keep].reshape(-1, 5)).reshape(z[keep].shape) * sig + mu
                for mod in models
            ]
            out += evaluate(name, mode, z[keep], S, B, A, l, o, days[keep])
    q = pd.DataFrame(out)
    ix = (
        q.query("mode=='direct' and period=='all' and support=='primary'")
        .sort_values("p")
        .index
    )
    assert len(ix) == 2
    q.loc[ix, "holm"] = np.minimum(
        1, np.maximum.accumulate(q.loc[ix, "p"].values * [2, 1])
    )
    q.to_csv("CROSS_REGION_RESULTS.csv", index=False)
    print(q[q.period == "all"].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
