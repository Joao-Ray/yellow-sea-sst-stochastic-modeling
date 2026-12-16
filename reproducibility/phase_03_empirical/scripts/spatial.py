"""Out-of-sample validation of empirical second moments on joint support."""

from base import *
from scipy.optimize import least_squares
from src.statistics.covariance_models import kernel
from functools import lru_cache

ii, jj = np.triu_indices(len(lat))
dx = abs(lon[ii] - lon[jj]) * 90
dy = abs(lat[ii] - lat[jj]) * 111.2
dist = np.hypot(dx, dy)
axis = np.where(dist == 0, 0, np.where(dx > dy, 1, 2))
code = np.floor(dist / 50).astype(int) * 3 + axis
codes = np.unique(code)
band = np.select([(lon < 121.5) & (lat >= 37), lat >= 37], [0, 1], default=2)
tile = (np.floor(lat) + np.floor(lon)) % 3
folds = [("year", dates.year.to_numpy() - 2023), ("region", band), ("tiles", tile)]
bins = []
scores = []
params = []


# Joint pair products and squared differences. Exclude pairs across season boundaries.
def binning(X, years, keep):
    out = []
    pairmask = keep[ii] & keep[jj]
    for lag in [0, 1, 7, 14, 30]:
        z = np.flatnonzero(years)
        z = z[(z >= lag) & years[z - lag]]
        y, x = X[z], X[z - lag]
        m, n = np.isfinite(y).astype(float), np.isfinite(x).astype(float)
        y, x = np.nan_to_num(y), np.nan_to_num(x)
        count = m.T @ n
        product = y.T @ x
        gamma = ((y * y).T @ n + m.T @ (x * x)) * 0.5 - product

        # pool both directions at positive lags, count each diagonal once
        def pair(t):
            return t[ii, jj] + (t[jj, ii] if lag else 0) * (ii != jj)

        a, b, c = map(pair, (count, product, gamma))

        def agg(q):
            return np.bincount(
                code[pairmask], weights=q[pairmask], minlength=max(code) + 1
            )[codes]

        tot = agg(a)
        u = tot > 0

        def ratio(q):
            return agg(q)[u] / tot[u]

        out.append(
            pd.DataFrame(
                dict(
                    lag=lag,
                    bin=codes[u] // 3,
                    axis=codes[u] % 3,
                    potential=agg(np.ones(len(ii)))[u],
                    pairs=agg(a > 0)[u],
                    n=tot[u],
                    km=ratio(a * dist),
                    dx=ratio(a * dx),
                    dy=ratio(a * dy),
                    cov=ratio(b),
                    gamma=ratio(c),
                )
            )
        )
    return pd.concat(out, ignore_index=True)


def predict(p, model, x):
    s, r, rho, nug = p[:4]
    d = x.km.values
    if model == "anis":
        d = np.hypot(x.dx.values, x.dy.values * p[4])
    k = (
        kernel(d, r, model if model in ("gauss", "matern32") else "exp")
        * rho**x.lag.values
    )
    if model == "mix":
        k = (1 - p[4]) * k + p[4] * kernel(d, p[5]) * p[6] ** x.lag.values
    return s * k + nug * ((d == 0) & (x.lag.values == 0))


for fld, X in [("gap", O - S), ("tree", forecasts(30)["Tree"] - S)]:
    for sea in ["DJF", "MAM", "JJA", "SON"]:
        days = dev & (seas == sea)
        for mode, part in folds:
            for j in range(3):
                data = []
                for stage in ["train", "test"]:
                    cond = (part == j) if stage == "test" else (part != j)
                    use = days & cond if mode == "year" else days
                    keep = cond if mode != "year" else np.ones(len(lat), bool)
                    # common training-only scalar seasonal mean, including for held locations
                    if stage == "train":
                        mu = np.nanmean(X[use][:, keep])
                    x = binning(X - mu, use, keep)
                    for k, v in dict(
                        field=fld, season=sea, mode=mode, fold=j, stage=stage, center=mu
                    ).items():
                        x[k] = v
                    data.append(x)
                tr, te = data
                for model in ["exp", "gauss", "matern32", "anis", "mix"]:
                    low = [0, 10, 0, 0]
                    up = [20, 1500, 0.9999, 20]
                    init = [0.6, 150, 0.85, 0.2]
                    if model == "anis":
                        low += [0.2]
                        up += [5]
                        init += [1.0]
                    if model == "mix":
                        low += [0, 10, 0]
                        up += [1, 1500, 0.9999]
                        init += [0.4, 40, 0.4]
                    weights = tr.n.values**0.25
                    fit = least_squares(
                        lambda p: weights * (predict(p, model, tr) - tr["cov"].values),
                        init,
                        bounds=(low, up),
                    )
                    info = dict(field=fld, season=sea, mode=mode, fold=j, model=model)
                    params.append(
                        dict(
                            **info,
                            **dict(
                                zip(
                                    [
                                        "sill",
                                        "km",
                                        "rho",
                                        "nugget",
                                        "shape",
                                        "km2",
                                        "rho2",
                                    ],
                                    fit.x,
                                )
                            ),
                            boundary=np.any(np.minimum(fit.x - low, up - fit.x) < 1e-3),
                            converged=fit.success
                        )
                    )
                    for z in data:
                        z[model] = predict(fit.x, model, z)
                    if len(te):
                        for key, sub in [
                            ("all", te),
                            ("space", te[te.lag == 0]),
                            ("temporal", te[te.axis == 0]),
                        ]:
                            if not len(sub):
                                continue
                            scores.append(
                                dict(
                                    **info,
                                    target=key,
                                    rmse=np.sqrt(
                                        np.average(
                                            (sub[model] - sub["cov"]) ** 2,
                                            weights=sub.n,
                                        )
                                    ),
                                    n=sub.n.sum()
                                )
                            )
                bins += data
        print(fld, sea, flush=True)
save(pd.concat(bins), "variogram")
save(params, "kernels")
save(scores, "spatial_cv")
