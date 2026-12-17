"""Archive-age controlled interval comparison with pre-target inputs."""

from common import *
from scipy.ndimage import uniform_filter1d
from scipy.stats import genpareto
from sklearn.ensemble import HistGradientBoostingRegressor
from src.statistics.bootstrap_inference import draws
import netCDF4 as nc

z = np.load(SAMPLE / "cube.npz")
dates = pd.DatetimeIndex(z["d"])
weights = z["w"]
v = z["v"].astype(float)
target = dates.year >= 2022
day = dates[target]
Y = v[target]
F = np.load(PHASE3_CACHE / "f46.npz")["Tree"].astype(float)
assert F.shape == Y.shape
i = np.flatnonzero(target)
assert np.array_equal(dates[i - 46], day - pd.Timedelta(days=46))
train = day.year == 2023
cal = day.year == 2024
origin = v[i - 46]
past = v[i - 53]
clim = dates.year < 2020


def dd(x):
    return pd.to_datetime("2000-" + x.strftime("%m-%d")).dayofyear.to_numpy() - 1


doy = dd(dates)
clim_mean = np.stack(
    [v[clim & (abs((doy - k + 183) % 366 - 183) <= 5)].mean(0) for k in range(366)]
)
clim_mean = uniform_filter1d(clim_mean, 31, axis=0, mode="wrap")
train_hist = v[clim]
hist_dates = dates[clim]
baseline = "2010-2019"
files = [
    CACHE / f"hist{year}-{month:02d}.nc"
    for year in range(1991, 2010)
    for month in range(1, 13)
]
short_climatology = bool(os.getenv("SST6_SHORT_CLIM"))
if not short_climatology:
    missing = [f.name for f in files if not f.exists()]
    if missing:
        raise FileNotFoundError(
            f"Primary 30-year climate baseline is incomplete: {missing[:6]}"
        )
    coords = np.load(SAMPLE / "phase2_fields.npz")
    parts = []
    all_dates = []
    for p in files:
        with nc.Dataset(p) as obs:
            ds = pd.to_datetime(
                [str(x) for x in nc.num2date(obs["time"][:], obs["time"].units)]
            )
            iy = np.abs(obs["lat"][:].data[:, None] - coords["lat"]).argmin(0)
            ix = np.abs(obs["lon"][:].data[:, None] - coords["lon"]).argmin(0)
            np.testing.assert_array_equal(obs["lat"][:][iy], coords["lat"])
            np.testing.assert_array_equal(obs["lon"][:][ix], coords["lon"])
            a = np.ma.filled(obs["sst"][:], np.nan)[:, iy, ix]
            assert np.isfinite(a).all()
            parts.append(a)
            all_dates.extend(ds)
    assert pd.DatetimeIndex(all_dates).equals(pd.date_range("1991-01-01", "2009-12-31"))
    train_hist = np.vstack(parts + [v[dates.year < 2021]])
    hist_dates = pd.date_range("1991-01-01", "2020-12-31")
    assert len(train_hist) == len(hist_dates)
    baseline = "1991-2020"
else:
    print("Sensitivity baseline: 2010–2019")
ix = dd(hist_dates)
limit = np.stack(
    [
        np.quantile(
            train_hist[abs((ix - k + 183) % 366 - 183) <= 5], [0.1, 0.9], axis=0
        )
        for k in range(366)
    ]
)
limit = uniform_filter1d(limit, 31, axis=0, mode="wrap")


def label(x):
    result = np.zeros_like(x)
    for k, seq in enumerate(x.T):
        a = np.flatnonzero(np.diff(np.r_[False, seq, False].astype(int)))
        good = [(s, t) for s, t in zip(a[::2], a[1::2]) if t - s >= 5]
        for idx, (s, t) in enumerate(good):
            if idx and s - good[idx - 1][1] <= 2:
                s = good[idx - 1][1]
            result[s:t, k] = True
    return result


err = abs(Y - F)
offset = F - clim_mean[dd(day)]
state = origin - clim_mean[dd(dates[i - 46])]
season = (day.month.to_numpy() % 12) // 3
met = np.load(SAMPLE / "phase2_fields.npz")


def cast(x):
    return np.broadcast_to(x, Y.shape)


X = np.stack(
    [
        offset,
        state,
        origin - past,
        abs(offset),
        cast(np.sin(2 * np.pi * dd(day) / 366)[:, None]),
        cast(np.cos(2 * np.pi * dd(day) / 366)[:, None]),
        cast(met["lat"]),
        cast(met["lon"]),
    ],
    2,
)
eps = 0.25
base = np.maximum(np.mean(err[train], axis=0), eps)
B = 1 + 0.0 * Y
anomaly_scale = B.copy()
for s in range(4):
    for q in [False, True]:
        m = (season[:, None] == s) & ((abs(offset) >= 1.0) == q)
        level = np.median((err[train] / base)[m[train]])
        anomaly_scale[m] = level
mod = HistGradientBoostingRegressor(
    loss="quantile",
    quantile=0.9,
    max_iter=100,
    max_leaf_nodes=15,
    min_samples_leaf=120,
    learning_rate=0.08,
    random_state=60918,
)
mod.fit(X[train].reshape(-1, 8), err[train].ravel())
Q = np.maximum(eps, mod.predict(X.reshape(-1, 8)).reshape(Y.shape))


def finite_quantile(x, coverage, axis=0):
    k = min(x.shape[axis] - 1, int(np.ceil(coverage * (x.shape[axis] + 1))) - 1)
    return np.partition(x, k, axis=axis).take(k, axis=axis)


def calibrate(scale):
    return scale * finite_quantile((err / scale)[cal], 0.95)


widths = {}
widths["fixed"] = calibrate(B)
widths["anomaly_scaled"] = calibrate(base * anomaly_scale)
widths["state_quantile"] = calibrate(Q)
# Sign of estimated archived-origin anomaly, never verified event labels.
cold_regime = (offset < -0.5) & (state < 0)
radius = np.empty_like(Y)
for k in [False, True]:
    one = (err / Q)[cal][cold_regime[cal] == k]
    radius[cold_regime == k] = finite_quantile(one, 0.95)
widths["state_split"] = Q * radius
block = (err / Q)[cal][:364].reshape(26, 14, Y.shape[1]).max(1)
widths["block14max"] = Q * finite_quantile(block, 0.95)
# Tail extrapolation is explicitly parametric, using only held calibration ratios.
q = (err / Q)[cal].ravel()
threshold = np.quantile(q, 0.90)
shape, _, scale = genpareto.fit(q[q > threshold] - threshold, floc=0)
widths["gpd_tail"] = Q * (threshold + genpareto.ppf(0.5, shape, scale=scale))
rows = []
bydate = []
groups = {
    "all": B.astype(bool),
    "cold": label(Y < limit[dd(day), 0]),
    "warm": label(Y > limit[dd(day), 1]),
    "summer": cast((season == 2)[:, None]),
    "transition": cast(np.isin(season, [1, 3])[:, None]),
    "origin_fast_cooling": origin - past < -1.0,
}
for y in [2025, 2026]:
    selected = day.year == y
    for name, r in widths.items():
        score = 2 * r + 40 * np.maximum(err - r, 0)
        for group, use0 in groups.items():
            use = use0[selected]
            z = err[selected] <= r[selected]
            n = use.sum()
            if n == 0:
                continue
            score_d = regional(np.where(use, score[selected], np.nan), weights)
            count = use.sum(1)
            covered = (use & z).sum(1)
            for date, c, k, sd in zip(day[selected], count, covered, score_d):
                bydate.append(
                    dict(
                        year=y,
                        date=date.date(),
                        method=name,
                        group=group,
                        n=c,
                        covered=k,
                        score=sd,
                    )
                )
            I = draws(selected.sum(), 30, 999, 60918)
            bt = covered[I].sum(1) / np.maximum(1, count[I].sum(1))
            rows.append(
                dict(
                    year=y,
                    method=name,
                    group=group,
                    climate=baseline,
                    cell_days=n,
                    days=np.count_nonzero(count),
                    coverage=z[use].mean(),
                    lo=np.quantile(bt, 0.025),
                    hi=np.quantile(bt, 0.975),
                    width=(2 * r[selected])[use].mean(),
                    score=score[selected][use].mean(),
                )
            )
print("GPD threshold, shape, scale", threshold, shape, scale)
save(
    rows,
    (
        "short_climatology_sensitivity"
        if os.getenv("SST6_SHORT_CLIM")
        else "extreme_intervals"
    ),
)
if not os.getenv("SST6_SHORT_CLIM"):
    save(bydate, "extreme_daily")
