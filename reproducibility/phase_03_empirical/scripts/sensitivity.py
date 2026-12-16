from base import *
from src.statistics.bootstrap_inference import draws
from src.statistics.partial_identification import lens

dd = pd.read_csv(B / "logs/daily.csv").query("h==30")
g = dd.g_SelectedRegionalAP.to_numpy()[~dev]
J = draws(len(g), 60, 1999, 3103)
I = draws(sum(dev), 60, 1999, 1031)
bias = dd.bias.to_numpy()[dev]
adjust = np.zeros((len(I), len(g)))
for s in np.unique(seas[~dev]):
    b = np.where(seas[dev] == s, bias, np.nan)
    adjust[:, seas[~dev] == s] = np.nanmean(b[I], 1)[:, None]
shift = dd.shift_SelectedRegionalAP.to_numpy()[~dev]
corr = shift - 2 * g * adjust


def select(x):
    return np.nanmean(np.take_along_axis(x, J, axis=1), 1)


diff = select(shift - corr)
print(
    "H1 independently resampled development and follow-up",
    np.nanquantile(diff, [0.025, 0.975]),
    "finite",
    np.isfinite(diff).sum(),
)
print(
    "absolute shift shrinkage",
    np.nanquantile(abs(np.nanmean(shift[J], 1)) - abs(select(corr)), [0.025, 0.975]),
)
for outcome in ["O_Selected", "A_Selected", "shift_SelectedRegionalAP"]:
    v = dd[outcome].values[~dev]
    if outcome.endswith("_Selected"):
        v = dd[outcome[0] + "_RegionalAP"].values[~dev] - v
    z = [np.where((cover[~dev] < 0.35) == j, v, np.nan) for j in [True, False]]
    print(
        "standardized",
        outcome,
        np.mean([np.nanmean(x) for x in z]),
        np.nanquantile(
            np.mean([np.nanmean(x[J], axis=1) for x in z], axis=0), [0.025, 0.975]
        ),
    )
# Conditional calibration diagnostics. No assumption of a transportable statistical budget.
buoy = pd.read_pickle(P / "buoy.pkl")
keys = sorted(
    buoy.platform.unique(), key=lambda s: hashlib.sha256(str(s).encode()).hexdigest()
)
sea = np.load(C / "cube.npz")["a"]
times = np.vstack(
    [np.load(C / (str(day.date()) + ".npz"))["time"][1, sea] for day in dates]
)
i, j = buoy.day.values, buoy.cell.values
print("UTC hour quantiles", np.quantile(times[mask], [0, 0.25, 0.5, 0.75, 1]))
buoy["hour"] = abs(
    (buoy.utc - buoy.utc.dt.normalize()).dt.total_seconds() / 3600 - times[i, j]
)
buoy["O"] = O[i, j] - buoy.temp
buoy["A"] = S[i, j] - buoy.temp
f = forecasts(30)
for k in ["EOF", "Tree"]:
    buoy[k] = f[k][i, j] - buoy.temp
buoy["split"] = np.select(
    [
        ~buoy.platform.isin(keys[::3]) & (buoy.utc.dt.year < 2025),
        buoy.platform.isin(keys[::3]) & (buoy.utc.dt.year == 2025),
    ],
    ["cal", "hold"],
    "other",
)
v = buoy[(buoy.hour <= 3) & buoy.A.notna() & (buoy.split != "other")].copy()
rows = []
for (split, season), a in v.groupby(["split", seas[v.day]]):
    for k in ["O", "A"]:
        x = a.groupby(["day", "platform"])[k].agg(["mean", "std", "size"])
        rows.append(
            dict(
                split=split,
                season=season,
                product=k,
                records=len(a),
                days=a.day.nunique(),
                bias=x["mean"].groupby(level=0).mean().mean(),
                within_platform_day_sd=np.sqrt((x["std"] ** 2).mean()),
            )
        )
save(rows, "anchor_season")


def metrics(a):
    g = a.EOF - a.Tree
    df = pd.DataFrame(
        dict(
            O=a.O**2,
            A=a.A**2,
            R=(a.O - a.A) ** 2,
            G=g**2,
            dO=(a.EOF - a.O) ** 2 - (a.Tree - a.O) ** 2,
            dA=(a.EOF - a.A) ** 2 - (a.Tree - a.A) ** 2,
        )
    )
    return df.groupby([a.day, a.platform]).mean().groupby(level=0).mean()


cal = metrics(v.query("split=='cal'")).reindex(range(731))
hold = metrics(v.query("split=='hold'")).mean()
# one-sided Bonferroni: reserve 0.025 for two proxy RMS margins, 0.025 for comparison
draw = draws(731, 30, 1999, 9503)
radii = []
ac = []
for k in ["O", "A"]:
    x = cal[k].values
    radius = np.sqrt(np.nanquantile(np.nanmean(x[draw], 1), 0.9875))
    radii.append(radius)
    print("proxy only", k, "cal upper", radius, "held RMS", np.sqrt(hold[k]))
    for lag in range(1, 61):
        s = cal[k]
        ac.append(
            dict(
                product=k,
                lag=lag,
                series="squared proxy discrepancy",
                r=s.autocorr(lag),
                n=(s.notna() & s.shift(lag).notna()).sum(),
            )
        )
save(ac, "anchor_acf")
print("held proxy geometry", hold.to_dict())
if sum(radii) >= np.sqrt(hold.R):
    print(
        "illustrative only",
        lens(hold.dO, hold.dA, np.sqrt(hold.G), np.sqrt(hold.R), *radii),
    )
else:
    print("held proxy geometry incompatible")
# Calendar-based residual autocorrelations, pooled within seasons, same cell
out = []
for name, val in [("gap", O - S), ("tree", f["Tree"] - S)]:
    for season in np.unique(seas):
        a = np.where((dev & (seas == season))[:, None], val, np.nan)
        for lag in [1, 2, 3, 7, 14, 21, 30, 45, 60]:
            y, x = a[lag:], a[:-lag]
            valid = np.isfinite(x + y)
            out.append(
                dict(
                    field=name,
                    season=season,
                    lag=lag,
                    n=valid.sum(),
                    acf=np.corrcoef(x[valid], y[valid])[0, 1],
                )
            )
save(out, "acf")
