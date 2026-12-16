from pathlib import Path
import numpy as np, pandas as pd, os, hashlib, json

from scipy.stats import norm
from src.statistics.bootstrap_inference import hac, draws

W = Path(os.environ["W"])
data = Path(os.environ["DATA"])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


manifest = []


def record(p):
    h = sha(p)
    manifest.append([str(p.relative_to(data)), p.stat().st_size, h])
    return h


def xyz(y, x):
    y, x = np.deg2rad(y), np.deg2rad(x)
    return np.column_stack([np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)])


def recover():
    checks = pd.read_csv("../phase_01_audit/logs/checksums.csv")
    for k in [
        "confirmation/locked_forecasts.npz",
        "confirmation/tree_models.joblib",
        "destination_validation/locked_forecasts.npz",
    ]:
        p = data / "processed" / k
        h = record(p)
        print(k, h, flush=True)
        assert h == checks[checks.path == "data/processed/" + k].declared.iloc[0]
    f = np.load(
        data / "processed/confirmation/locked_forecasts.npz", allow_pickle=False
    )
    lat, lon, m, w = [f[k] for k in ["lat", "lon", "fixed_mask", "weights"]]
    dates = pd.to_datetime(f["dates"][:1096])
    O = f["analysis"][:1096].astype(float)
    E, T, V = [
        f["h30__" + k][:1096].astype(float)
        for k in ("eof_ar_increments", "eof_extra_trees", "eof_var_ridge")
    ]
    assert np.array_equal(dates, pd.date_range("2023", "2025-12-31"))
    A = np.full_like(O, np.nan)
    hour = A.copy()
    for i, dt in enumerate(dates):
        path = data / "raw/confirmation" / ("amsr2-" + str(dt.date()) + ".npz")
        record(path)
        with np.load(path) as z:
            assert np.all(z["lat"][np.where(m)[0]] == lat) and np.all(
                z["lon"][np.where(m)[1]] == lon
            )
            a, t = [z[k][1, m] for k in ("SST", "time")]
            ok = (a >= -3) & (a <= 35) & (t >= 0) & (t < 24)
            for k in ("land", "coast", "sea_ice", "noobs"):
                ok &= z[k + "_mask"][1, m] == 0
            if ok.sum() >= 20:
                A[i, ok] = a[ok]
            hour[i] = t
        if i % 200 == 0:
            print(i, flush=True)
    mask = np.isfinite(A)
    ww = w * mask
    c = ww.sum(1)
    ww /= np.where(c > 0, c, np.nan)[:, None]
    l1, l2 = [np.sum(ww * np.nan_to_num((q - A) ** 2), 1) for q in [E, T]]
    d = l1 - l2
    dm = np.nanmean(d)
    sd = hac(d, 59)
    month = dates.month
    out = dict(
        days=int((c > 0).sum()),
        improve=100 * (1 - np.sqrt(np.nanmean(l2) / np.nanmean(l1))),
        D=dm,
        se=sd,
        p=2 * norm.sf(abs(dm / sd)),
        winter_summer=np.nanmean(d[month % 12 < 3])
        - np.nanmean(d[(month >= 6) & (month <= 8)]),
        never=int((~mask.any(0)).sum()),
        zero_area=w[~mask.any(0)].sum() / sum(w),
        covered=c.mean() / sum(w),
    )
    print(out, flush=True)
    json.dump(out, open("logs/replay.json", "w"), indent=2)
    np.savez(
        W / "fields.npz",
        O=O,
        E=E,
        T=T,
        V=V,
        A=A,
        lat=lat,
        lon=lon,
        w=w,
        dates=dates.values,
        m=m,
        hour=hour,
    )
    iq = []
    for path in sorted((data / "raw/insitu").glob("iquam-202[345]??.npz")):
        record(path)
        with np.load(path) as z:
            a = pd.DataFrame(dict(z))
        a["utc"] = pd.Timestamp("1981-01-01") + pd.to_timedelta(
            a.time.astype(float), unit="s"
        )
        a["temp"] = a.sst.astype(float) - 273.15
        iq.append(
            a[
                (a.quality_level == 5)
                & a.platform_type.isin([2, 3, 4, 6, 8])
                & a.temp.between(-2, 35)
                & a.platform_id.str.strip().ne("")
                & ((a.sst_flags.astype(int) & 3) == 0)
                & (a.utc.dt.strftime("%Y%m") == path.stem[-6:])
            ]
        )
    assert len(iq) == 36
    a = pd.concat(iq, ignore_index=True)

    def nearest(b):
        y, x, u, v = map(
            np.deg2rad,
            [b.lat.to_numpy(float)[:, None], b.lon.to_numpy(float)[:, None], lat, lon],
        )
        z = np.sin((y - u) / 2) ** 2 + np.cos(y) * np.cos(u) * np.sin((x - v) / 2) ** 2
        return 2 * np.sqrt(z.min(1)), z.argmin(1)

    dist, ix = [
        np.concatenate(t)
        for t in zip(*(nearest(a.iloc[j : j + 2000]) for j in range(0, len(a), 2000)))
    ]
    a["km"] = 12742.0176 * np.arcsin(dist / 2)
    a["day"] = dates.get_indexer(a.utc.dt.normalize())
    i = a.day.to_numpy()
    a["gap"] = abs(
        (a.utc - a.utc.dt.normalize()).dt.total_seconds() / 3600 - hour[i, ix]
    )
    a["O"] = O[i, ix] - a.temp
    a["A"] = A[i, ix] - a.temp
    a["id"] = a.platform_type.astype(str) + "_" + a.platform_id
    a["season"] = a.utc.dt.month % 12 // 3
    a["year"] = a.utc.dt.year
    a["north"] = a.lat >= 36
    keys = sorted(
        a.loc[a.km <= 20, "id"].unique(),
        key=lambda s: hashlib.sha256(s.encode()).hexdigest(),
    )
    print("counts", len(keys), sum(a.km <= 20))
    a = a[a.id.isin(keys) & a.A.notna()].copy()
    a["hold"] = a.id.isin(keys[::3])
    a["R"] = (a.O - a.A) ** 2
    a[["O", "A"]] = a[["O", "A"]] ** 2
    pd.DataFrame(manifest, columns=["local_relative", "bytes", "sha256"]).to_csv(
        "logs/archive.csv", index=False
    )
    a[
        [
            "day",
            "id",
            "km",
            "gap",
            "year",
            "north",
            "platform_type",
            "season",
            "hold",
            "O",
            "A",
            "R",
        ]
    ].to_csv(W / "pairs.csv", index=False)


def daily(x):
    return x.groupby(["day", "id"])[["O", "A", "R"]].mean().groupby(level=0).mean()


def audit():
    a = pd.read_csv(W / "pairs.csv")
    rows = []
    cfg = json.load(open("configs/match.json"))
    for km in cfg["km"]:
        for h in cfg["hours"]:
            b = a[(a.km <= km) & (a.gap <= h)]
            for split, v in [
                ("cal", b[~b.hold & (b.year < 2025)]),
                ("hold", b[b.hold & (b.year == 2025)]),
                ("all", b),
            ]:
                q = daily(v)
                out = dict(
                    km=km,
                    h=h,
                    split=split,
                    records=len(v),
                    days=len(q),
                    platforms=v.id.nunique(),
                    **np.sqrt(q.mean()).to_dict(),
                )
                if split == "cal":
                    z = q.reindex(range(731)).values[draws(731, 30, 1999, 9503), :2]
                    out.update(
                        zip(
                            ["upperO", "upperA"],
                            np.sqrt(
                                np.nanquantile(np.nanmean(z, axis=1), 0.9875, axis=0)
                            ),
                        )
                    )
                rows.append(out)
    df = pd.DataFrame(rows)
    df.to_csv("logs/matching.csv", index=False)
    print(df.query("km==20 and h==3"))
    b = a[(a.km <= 20) & (a.gap <= 3)]
    rows = []
    for col in ["id", "north", "year", "split"]:
        for j, val in enumerate(sorted(b[col].unique()) if col != "split" else [None]):
            train, test = (
                (b[b[col] != val], b[b[col] == val])
                if col != "split"
                else (b[~b.hold & (b.year < 2025)], b[b.hold & (b.year == 2025)])
            )
            for k in ["O", "A"]:
                base = daily(train)[k].mean()
                for group in [
                    [],
                    ["season"],
                    ["platform_type"],
                    ["season", "platform_type"],
                ]:
                    t = test.copy()
                    t["estimate"] = base
                    t["seen"] = True
                    if group:
                        x = (
                            train.groupby(group + ["day", "id"])[k]
                            .mean()
                            .reset_index()
                            .groupby(group)[k]
                            .agg(["size", "mean"])
                        )
                        t = t.join(x, on=group)
                        t["seen"] = t["size"].notna()
                        t["estimate"] = (
                            (t["mean"] * t["size"] + 30 * base) / (t["size"] + 30)
                        ).fillna(base)
                    t["abs_error"] = abs(t.estimate - t[k])
                    u = (
                        t.groupby(["day", "id"])[[k, "estimate", "abs_error", "seen"]]
                        .mean()
                        .groupby(level=0)
                        .mean()
                        .mean()
                    )
                    rows.append(
                        [
                            col,
                            j,
                            k,
                            "+".join(group) or "pooled",
                            len(t),
                            np.sqrt(u[k]),
                            np.sqrt(u.estimate),
                            u.abs_error,
                            u.seen,
                        ]
                    )
    pd.DataFrame(
        rows,
        columns="omit fold product estimator n rms predicted mae_squared seen".split(),
    ).to_csv("logs/folds.csv", index=False)


if __name__ == "__main__":
    recover()
    audit()
