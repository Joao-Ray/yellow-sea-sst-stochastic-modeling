"""State association, heat-budget proxies and calibration-transport diagnostics."""

from common import *
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from src.statistics.bootstrap_inference import draws
from scipy.stats import spearmanr
from scipy.spatial import cKDTree
import json

prior = PHASE.parent
z = np.load(SAMPLE / "phase2_fields.npz")
dates = pd.DatetimeIndex(z["date"])
O, A, w, lat, lon = (z[k] for k in ("O", "A", "w", "lat", "lon"))
e = dict(np.load(PHASE3_CACHE / "environment.npz"))
f = np.load(PHASE3_CACHE / "f30.npz")
tree, eof = (f[k][-len(dates) :].astype(float) for k in ("Tree", "EOF"))
g = eof - tree
delta = 2 * g * (O - A)
d_o = (eof - O) ** 2 - (tree - O) ** 2
d_a = d_o + delta
np.testing.assert_allclose(d_a, (eof - A) ** 2 - (tree - A) ** 2, atol=1e-12)
weather = pd.read_csv(
    prior / "phase_03_empirical/logs/weather.csv", index_col=0
).reindex(dates.strftime("%Y-%m-%d"))
ix = cKDTree(np.c_[lat, lon])
q = {(y, x): k for k, (y, x) in enumerate(zip(lat, lon))}
ny = np.array(
    [
        [q.get((y + off, x), k) for k, (y, x) in enumerate(zip(lat, lon))]
        for off in [-0.25, 0.25]
    ]
)
nx = np.array(
    [
        [q.get((y, x + off), k) for k, (y, x) in enumerate(zip(lat, lon))]
        for off in [-0.25, 0.25]
    ]
)
sstx = (O[:, nx[1]] - O[:, nx[0]]) / (0.5 * 111.195 * np.cos(np.deg2rad(lat)))
ssty = (O[:, ny[1]] - O[:, ny[0]]) / (0.5 * 111.195)
gradient = np.hypot(sstx, ssty)
badgrad = (
    (ny[0] == np.arange(len(w)))
    | (ny[1] == np.arange(len(w)))
    | (nx[0] == np.arange(len(w)))
    | (nx[1] == np.arange(len(w)))
)
gradient[:, badgrad] = np.nan


def field(x):
    return np.broadcast_to(x, O.shape)


# No satellite product differences are supplied as predictors.
features = dict(
    sin=field(np.sin(dates.dayofyear.to_numpy()[:, None] * 2 * np.pi / 365.25)),
    cos=field(np.cos(dates.dayofyear.to_numpy()[:, None] * 2 * np.pi / 365.25)),
    lat=field(lat),
    lon=field(lon),
    depth=field(e["depth"]),
    coast=field(e["coast"]),
    mld=e["mld"],
    temperature_contrast=e["surface"] - e["sub"],
    gradient=gradient,
    current=e["current"],
    bottom=e["bottom"],
    surf_bottom=e["surface"] - e["bottom"],
    heat=field(weather.heat.values[:, None]),
    stress=field(weather.stress.values[:, None]),
    forecast_sep=g,
    coverage=field((np.isfinite(A) @ w)[:, None]),
)
names = list(features)
X = np.stack(list(features.values()), -1)
joint = np.isfinite(A)
region = np.select([(lat >= 37) & (lon < 121.5), lat >= 37], [0, 1], default=2)
rows = []
boot = []
for fold, spatial in [("time", np.ones(len(lat), bool))] + [
    (f"region_{k}", region == k) for k in range(3)
]:
    train_day = dates.year < 2025
    eval_day = dates.year == 2025
    train = joint & train_day[:, None] & (~spatial if fold != "time" else True)
    test = joint & eval_day[:, None] & spatial
    for name, cols in [
        ("calendar_position", list(range(4))),
        ("state", list(range(len(names) - 2))),
        ("state_and_support", list(range(len(names)))),
    ]:
        estimator = make_pipeline(
            SimpleImputer(add_indicator=True), StandardScaler(), Ridge(alpha=100)
        )
        estimator.fit(
            X[train][:, cols],
            delta[train],
            ridge__sample_weight=(w * train)[train] * len(w),
        )
        pred = np.full_like(A, np.nan)
        pred[test] = estimator.predict(X[test][:, cols])
        target = regional(np.where(test, delta, np.nan), w)
        forecast = regional(pred, w)
        mse = regional((pred - delta) ** 2, w)
        days = np.isfinite(mse)
        baseline = regional(np.where(test, d_o, np.nan), w)
        rows.append(
            dict(
                fold=fold,
                method=name,
                days=sum(days),
                cell_days=test.sum(),
                score_rmse=np.sqrt(np.nanmean(mse)),
                daily_rmse=np.sqrt(np.nanmean((forecast - target) ** 2)),
                rank_switch_accuracy=np.nanmean(
                    np.where(
                        days,
                        ((baseline + forecast) * baseline < 0)
                        == ((baseline + target) * baseline < 0),
                        np.nan,
                    )
                ),
                avg_target=np.nanmean(target),
                avg_guess=np.nanmean(forecast),
            )
        )
        if fold == "time":
            for k in np.flatnonzero(eval_day):
                boot.append(
                    dict(
                        date=dates[k].date(),
                        method=name,
                        mse=mse[k],
                        daily_target=target[k],
                        daily_guess=forecast[k],
                    )
                )
save(rows, "state_prediction")
save(boot, "state_daily")
tbl = pd.DataFrame(boot).pivot(index="date", columns="method", values="mse")
print(
    "Calendar minus state MSE 60d interval",
    np.nanquantile(
        np.nanmean(
            (tbl.calendar_position - tbl.state).values[
                draws(len(tbl), 60, 1999, 60918)
            ],
            1,
        ),
        [0.025, 0.975],
    ),
)

# Frozen source observations, using Phase 4 grouped public summaries for exact original radii.
match = pd.read_csv(prior / "phase_04_validation/logs/matching.csv")
print("Anchor columns:", list(match))
match.to_csv(RESULTS / "anchor_gates.csv", index=False)
for filename in ("folds.csv", "archive.csv", "replay.json"):
    source = prior / "phase_04_validation" / "logs" / filename
    (LOGS / ("p4_" + filename)).write_bytes(source.read_bytes())

# Ocean diagnostics from daily observation and GLORYS monthly matched state.
# Compute vector transport from the original surface component Zarr chunks where available.
from numcodecs import Blosc

meta = json.loads((PHASE3_CACHE / "cmpdata.meta").read_text())["metadata"]


def decode(key, path):
    a = meta[key + "/.zattrs"]
    m = meta[key + "/.zarray"]
    x = (
        np.frombuffer(Blosc().decode(path.read_bytes()), dtype=m["dtype"])
        .reshape(m["chunks"])
        .astype(float)
    )
    x[x == m["fill_value"]] = np.nan
    return x * a.get("scale_factor", 1) + a.get("add_offset", 0)


ys = decode("latitude", PHASE3_CACHE / "cmp_latitude_0")
xs = decode("longitude", PHASE3_CACHE / "cmp_longitude_0")
iy = np.abs(ys[:, None] - lat).argmin(0)
ix = np.abs(xs[:, None] - lon).argmin(0)
months = dates.to_period("M")
time = np.concatenate([decode("time", PHASE3_CACHE / f"cmp_time_{j}") for j in [0, 1]])[
    : meta["time/.zarray"]["shape"][0]
]
mi = (
    pd.to_datetime(time, unit="h", origin="1950-01-01")
    .to_period("M")
    .get_indexer(months)
)
assert (mi // 68 == 5).all()
mi = mi % 68


def surf(key):
    x = np.full(O.shape, np.nan)
    for j, k in sorted(set(zip(iy // 64, ix // 64))):
        f = PHASE3_CACHE / f"cmp_{key}_5.24.{j}.{k}"
        take = (iy // 64 == j) & (ix // 64 == k)
        if f.exists():
            x[:, take] = decode(key, f)[mi, 1][:, iy[take] % 64, ix[take] % 64]
    return x


u, v = surf("uo"), surf("vo")
availability = np.isfinite(u + v + e["current"])
np.testing.assert_allclose(
    np.hypot(u, v)[availability], e["current"][availability], atol=1e-8
)
T = e["surface"]
tx = (T[:, nx[1]] - T[:, nx[0]]) / (500 * 111.195 * np.cos(np.deg2rad(lat)))
ty = (T[:, ny[1]] - T[:, ny[0]]) / 55597.5
advection = -(u * tx + v * ty) * 86400
advection[:, badgrad] = np.nan
H = e["mld"]
Q = weather.heat.values[:, None]
qscale = 86400 / (1025 * 3990 * H)
surf_flux = Q * qscale
monthly = []
for p in pd.period_range("2023-02", "2025-11", freq="M"):
    k0, k1, k2 = (np.flatnonzero(months == v)[0] for v in [p - 1, p, p + 1])
    storage = (T[k2] - T[k0]) / (dates[k2] - dates[k0]).days
    adv = advection[k1]
    flux = np.nanmean(Q[months == p]) * qscale[k1]
    vals = np.stack(
        [
            (np.nanmean(Q[months == p]) + dq) * qscale[k1] / dh
            for dq in [-20, 20]
            for dh in [0.8, 1.2]
        ]
    )
    leftover = storage - adv - flux
    jointly = np.isfinite(leftover)
    if not jointly.any():
        continue
    for group, condition in [
        ("all", jointly),
        ("shallow_mld", jointly & (H[k1] < 15)),
        ("deeper_mld", jointly & (H[k1] >= 15)),
        (
            "cold_bottom",
            jointly
            & (lat < 37)
            & (e["depth"] >= 30)
            & (e["sub"][k1] < 10)
            & (e["bottom"][k1] < 10)
            & (T[k1] - e["bottom"][k1] >= 5),
        ),
    ]:
        if not condition.any():
            continue

        def mean(a):
            return np.average(a[condition], weights=w[condition])

        monthly.append(
            dict(
                month=str(p),
                group=group,
                cells=condition.sum(),
                storage=mean(storage),
                advection=mean(adv),
                surface_flux=mean(flux),
                residual_proxy=mean(leftover),
                proxy_min=mean(storage - adv - np.max(vals, 0)),
                proxy_max=mean(storage - adv - np.min(vals, 0)),
                mld=mean(H[k1]),
                mean_q=np.nanmean(Q[months == p]),
                n_rss=np.isfinite(A[months == p][:, condition]).sum(),
                mean_shift=np.nanmean(regional(delta[months == p], w * condition)),
            )
        )
out = save(monthly, "heat_budget")
s = out.query("group=='all'").dropna()
month = pd.to_datetime(s.month).dt.month
a = s.residual_proxy - s.groupby(month).residual_proxy.transform("mean")
b = s.mean_shift - s.groupby(month).mean_shift.transform("mean")
print(
    "heat budget median |residual|",
    s.residual_proxy.abs().median(),
    "Spearman raw",
    spearmanr(s.residual_proxy, s.mean_shift).statistic,
    "season-centred",
    spearmanr(a, b).statistic,
)
