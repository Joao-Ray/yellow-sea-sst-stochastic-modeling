from base import *
from src.statistics.bootstrap_inference import hac

e = dict(np.load(P / "environment.npz"))
depth, coast, mld, ice = [e[k] for k in ["depth", "coast", "mld", "ice"]]
wx = pd.read_csv(L / "weather.csv", index_col=0)
assert pd.to_datetime(wx.index).equals(dates)
allcov = pd.concat([pd.read_csv(A / "logs" / f"coverage{y}.csv") for y in [2023, 2026]])
groups = []
for (domain, passage), v in allcov.groupby(["domain", "passage"]):
    for period, idx in [("dev", dev), ("2026", ~dev)]:
        x = v.set_index("date").loc[dates[idx].strftime("%Y-%m-%d")]
        for definition, c in [("all", x), ("scored", x[x.n >= 20])]:
            groups.append(
                dict(
                    domain=domain,
                    passage=passage,
                    era=period,
                    definition=definition,
                    n=len(c),
                    mean_area=c.weight.mean(),
                    median_area=c.weight.median(),
                )
            )
save(groups, "area")
night = allcov.query("domain=='source' and passage=='descending'").weight.to_numpy()
np.testing.assert_allclose(night[ok], cover[ok])
sea = np.load(C / "cube.npz")["a"]
raw = []
for stamp in dates:
    with np.load(C / (str(stamp.date()) + ".npz")) as a:
        y = a["SST"][1, sea]
        t = a["time"][1, sea]
        raw.append((y >= -3) & (y <= 35) & (t >= 0) & (t < 24))
raw = np.array(raw) & ~e["flags"].any(1)
np.testing.assert_allclose(raw @ w, night, atol=1e-10)


def field(x):
    return np.broadcast_to(x, O.shape)


bohai = (lon < 121.5) & (lat >= 37)
summer = (seas == "JJA")[:, None]
eligible = (
    (depth >= 30) & ~bohai & summer & np.isfinite(e["bottom"] + e["sub"] + e["surface"])
)
cold = (e["bottom"] < 10) & (e["sub"] < 10) & (e["surface"] - e["bottom"] >= 5)
zones = dict(
    all=True,
    Bohai=bohai,
    North=~bohai & (lat >= 37),
    South=lat < 37,
    near=coast < 50,
    offshore=coast >= 50,
    shallow=depth < 30,
    shelf=(depth >= 30) & (depth < 60),
    deep=depth >= 60,
    MLD1=mld < 10,
    MLD2=(mld >= 10) & (mld < 30),
    MLD3=mld >= 30,
    cold=eligible & cold,
    reference=eligible & ~cold,
    current_high=e["current"] >= 0.15,
    current_low=e["current"] < 0.15,
    ice=ice > 0,
    noice=ice == 0,
)
for k in ["wind", "heat"]:
    for j, name in enumerate(["low", "high"]):
        zones[k + "_" + name] = wx[k + "_high"].eq(bool(j)).values[:, None]
for s in np.unique(seas):
    zones[s] = (seas == s)[:, None]
f = forecasts(30)
dd = pd.read_csv(B / "logs/daily.csv").query("h==30")
g = dd.g_SelectedRegionalAP.to_numpy()
stats = []
for key, z0 in zones.items():
    for era, ind in [("dev", dev), ("2026", ~dev)]:
        z = field(z0) & ind[:, None]
        if z.sum() == 0:
            continue
        good = z & mask
        weights = good * w
        weights /= np.maximum(weights.sum(1), 1e-12)[:, None]
        a = dict(
            zone=key,
            era=era,
            total=z.sum(),
            raw_share=raw[z].mean(),
            scored=good.sum(),
            days=good.any(1).sum(),
        )
        if good.any():

            def day(x):
                return daily(x, weights)

            for k, y in [("O", O), ("A", S)]:
                for model, fc in f.items():
                    a[k + "_" + model] = np.sqrt(np.nanmean(day((fc - y) ** 2)))
                a[k] = day((f["EOF"] - y) ** 2 - (f["Tree"] - y) ** 2)
            o, b = a.pop("O"), a.pop("A")
            a.update(
                DO=np.nanmean(o),
                DA=np.nanmean(b),
                daily_flip=np.nanmean((o * b < 0)[np.isfinite(b)]),
                shift=np.nanmean(b - o),
                regional_shift=np.nanmean(2 * g * day(O - S)),
                gap=np.sqrt(np.nanmean(day((O - S) ** 2))),
                se=hac(b[ind], 59) if a["days"] > 1 else np.nan,
            )
        stats.append(a)
save(stats, "zones")
save(
    pd.DataFrame(
        dict(
            lat=lat,
            lon=lon,
            depth=depth,
            coast=coast,
            coverage=raw[dev].mean(0),
            mean_mld=np.nanmean(mld[dev], 0),
            cold_days=(eligible & cold & dev[:, None]).sum(0),
            bias=np.nanmean((O - S)[dev], 0),
            eligible=(eligible & dev[:, None]).sum(0),
        )
    ),
    "geography",
)
print(
    "never raw, never scored",
    sum(~raw[dev].any(0)),
    sum(~mask[dev].any(0)),
    raw[dev].mean(),
    "flags",
    e["flags"][dev].mean((0, 2)),
)
# descriptive standardized linear models, robust sandwich by calendar day
x = dict(
    lat=field(lat),
    lon=field(lon),
    depth=field(depth),
    coast=field(coast),
    mld=mld,
    sin=field(np.sin(dates.dayofyear.to_numpy() * 2 * np.pi / 365.25)[:, None]),
    cos=field(np.cos(dates.dayofyear.to_numpy() * 2 * np.pi / 365.25)[:, None]),
)
for k in ["wind", "heat", "precip"]:
    x[k] = field(wx[k].values[:, None])
output = []


def fit(y, label, visible):
    design = x.copy()
    if visible:
        design["coverage"] = field(night[:, None])
    keep = dev[:, None] & np.isfinite(y)
    for a in design.values():
        keep &= np.isfinite(a)
    X = np.column_stack([a[keep] for a in design.values()])
    X = (X - X.mean(0)) / X.std(0)
    X = np.c_[np.ones(len(X)), X]
    v = y[keep]
    b = np.linalg.lstsq(X, v, rcond=None)[0]
    influences = X @ np.linalg.inv(X.T @ X)
    ids = np.nonzero(keep)[0]
    for i, key in enumerate(["constant"] + list(design)):
        u = np.bincount(ids, weights=influences[:, i] * (v - X @ b), minlength=sum(dev))
        se = hac(u, 59) * len(u)
        output.append(
            dict(
                outcome=label,
                covariate=key,
                n=len(X),
                coef=b[i],
                se=se,
                lo=b[i] - 1.96 * se,
                hi=b[i] + 1.96 * se,
            )
        )


fit(raw.astype(float), "availability", False)
a, b = [(f["EOF"] - y) ** 2 - (f["Tree"] - y) ** 2 for y in [O, S]]
fit(np.where(mask, (a * b < 0).astype(float), np.nan), "flip", True)
fit(b - a, "shift", True)
save(output, "regression")
