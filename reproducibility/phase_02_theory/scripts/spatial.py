"""Observed fields only. Fit binned composite moments, hold out 2025 and eastern cells."""

from pathlib import Path
import numpy as np, pandas as pd
from scipy.spatial.distance import cdist
from scipy.optimize import least_squares
from src.statistics.covariance_models import kernel, space_time, check_psd

L = Path(__file__).resolve().parents[1] / "logs"
z = np.load("/tmp/sst-samples/phase2_fields.npz")
dates = pd.DatetimeIndex(z["date"])
lat, lon = z["lat"], z["lon"]
xy = np.c_[111.2 * (lon - 122) * np.cos(np.radians(36)), 111.2 * (lat - 36)]
D = cdist(xy, xy)
direction = (abs(xy[:, None, 0] - xy[:, 0]) > abs(xy[:, None, 1] - xy[:, 1])).astype(
    int
)
ii, jj = np.triu_indices(len(D))
east = lon >= 123
m = np.isfinite(z["A"])
bins = []
fits = []
support = []
ac = []
for season, months in [("JJA", [6, 7, 8]), ("DJF", [12, 1, 2])]:
    use = dates.month.isin(months) & (dates.year < 2026)
    valid = m & use[:, None]
    cnt = valid.astype(float).T @ valid
    for part, counts in [
        ("cells", np.diag(cnt)),
        ("pairs", cnt[np.triu_indices(len(D), 1)]),
    ]:
        support.append(
            dict(
                season=season,
                part=part,
                n=len(counts),
                zero=(counts == 0).sum(),
                less30=(counts < 30).sum(),
                median=np.median(counts),
                maximum=counts.max(),
            )
        )
    pd.DataFrame(dict(lat=lat, lon=lon, days=np.diag(cnt).astype(int))).to_csv(
        L / f"cells_{season}.csv", index=False
    )
    pd.DataFrame(
        dict(i=ii, j=jj, km=D[ii, jj].round(2), days=cnt[ii, jj].astype(int))
    ).to_csv(
        L / f"counts_{season}.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    for field, f in [
        ("O-A", z["O"] - z["A"]),
        ("Tree-A", z["Tree"] - z["A"]),
        ("EOF-A", z["EOF"] - z["A"]),
        ("delta", (z["EOF"] - z["A"]) ** 2 - (z["Tree"] - z["A"]) ** 2),
    ]:
        mean = np.nanmean(f[use & (dates.year <= 2024)][:, ~east])
        x = f - mean
        for part in ["train", "year", "east"]:
            days = use & (
                (dates.year == 2025) if part == "year" else (dates.year < 2025)
            )
            mask = days[:, None] & m & (east if part == "east" else ~east)
            M = mask.astype(float)
            V = np.where(mask, x, 0.0)
            for lag in [0, 1, 7, 14, 30]:
                a, b = slice(None, len(x) - lag), slice(lag, None)
                C = M[a].T @ M[b]
                P = V[a].T @ V[b]
                Q = (V[a] ** 2).T @ M[b] + M[a].T @ (V[b] ** 2)
                trace = C.trace()
                if trace > 0:
                    ac.append(
                        dict(
                            field=field,
                            season=season,
                            part=part,
                            lag=lag,
                            n=int(trace),
                            cov=P.trace() / trace,
                        )
                    )
                # Pool both directions, isolate zero distance and the two axes.
                k = (np.ceil(D / 50) * 2 + direction).astype(int)
                sums = lambda h: np.bincount(k.ravel(), weights=h.ravel())
                N = sums(C)
                km, prod, sq = sums(C * D), sums(P), sums(Q - 2 * P)
                for g in np.where(N >= 100)[0]:
                    bins.append(
                        dict(
                            field=field,
                            season=season,
                            part=part,
                            lag=lag,
                            bin=g // 2,
                            axis="EW" if g % 2 else "NS",
                            km=km[g] / N[g],
                            n=int(N[g]),
                            moment=prod[g] / N[g],
                            gamma=sq[g] / (2 * N[g]),
                        )
                    )
        df = pd.DataFrame(
            [r for r in bins if r["field"] == field and r["season"] == season]
        )
        train = df.query("part=='train'")
        limit = float(train.query("lag==0 and bin==0").moment.iloc[0])

        def model(t, tab, fam):
            km, lag = tab.km.values, tab.lag.values
            u = t[0] * kernel(km, t[1], fam) * t[2] ** lag + t[3] * (
                (km == 0) & (lag == 0)
            )
            if len(t) > 4:
                u += t[4] * kernel(km, t[5], fam) * t[6] ** lag
            return u * limit

        for fam in ["exp", "gauss", "matern32"]:
            for mix in [False, True]:
                x0 = [0.65, 100, 0.7, 0.35] + ([0.15, 400, 0.2] if mix else [])
                lower = [0, 5, 0, 0] + ([0, 5, 0] if mix else [])
                upper = [3, 1500, 0.999, 3] + ([3, 1500, 0.999] if mix else [])
                res = least_squares(
                    lambda t: (model(t, train, fam) - train.moment.values) / limit,
                    x0,
                    bounds=(lower, upper),
                )
                t = res.x
                assert res.success

                def error(part):
                    sub = df[df.part == part]
                    return (
                        np.sqrt(np.mean((model(t, sub, fam) - sub.moment.values) ** 2))
                        / limit
                    )

                terms = [(limit * t[0], t[1], t[2], fam)]
                if mix:
                    terms.append((limit * t[4], t[5], t[6], fam))
                K = space_time(D, 0, terms) + np.eye(len(D)) * t[3] * limit
                check_psd(K)
                fits.append(
                    dict(
                        season=season,
                        field=field,
                        kernel=fam,
                        mixed=mix,
                        train=error("train"),
                        year=error("year"),
                        east=error("east"),
                        variance=limit,
                        nugget=t[3] * limit,
                        scale=t[1],
                        phi=t[2],
                        sill=limit * t[0],
                        scale2=t[5] if mix else None,
                        phi2=t[6] if mix else None,
                        sill2=limit * t[4] if mix else None,
                        edge=bool(
                            np.any(
                                np.isclose(t, lower, atol=1e-4)
                                | np.isclose(t, upper, atol=1e-4)
                            )
                        ),
                        min_eigen=np.linalg.eigvalsh(K)[0],
                    )
                )
for k, rr in [
    ("spatial_fit", fits),
    ("variogram", bins),
    ("support", support),
    ("lag", ac),
]:
    pd.DataFrame(rr).to_csv(L / (k + ".csv"), index=False)
print(pd.DataFrame(support))
print(pd.DataFrame(fits).query("field=='O-A'").round(4).to_string(index=False))
