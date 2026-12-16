"""Independent paired rescoring with regenerated forecasts. Never fill missing dates."""

from core import *
from src.models.anomaly_transfer import ClimateScale, fit_seasonal, design, decode
from src.models.process_transfer import fit_increment
from src.anomaly_benchmarks import fit_decay
from src.insitu import equal_platform_daily
from src.evaluation.bootstrap import skill_interval
from scipy.spatial import cKDTree
from statsmodels.stats.multitest import multipletests

q = np.load(cache / "cube.npz")
d = pd.DatetimeIndex(q["d"])
test = d.year >= 2023
dates = d[test]
yy, xx = np.meshgrid(f["spatial_mask"]["lat"], f["spatial_mask"]["lon"], indexing="ij")


def xyz(y, x):
    y, x = np.radians(np.asarray(y, float)), np.radians(np.asarray(x, float))
    return 6371.0088 * np.c_[np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)]


def nearest(m, y, x):
    dist, idx = cKDTree(xyz(yy[m], xx[m])).query(xyz(y, x))
    return 12742.0176 * np.arcsin(dist / 12742.0176), idx


def east():
    vals = []
    for i in range(200):
        with xr.open_dataset(cache / str(i)) as ds:
            g = ds.sst.sel(lat=slice(31, 42), lon=slice(117, 128))
            if not i:
                m = grid_mask(
                    shape(read(cache / "1946")["features"][0]["geometry"]), g.lat, g.lon
                ).values & np.isfinite(g[0].values)
            vals.append(g.values[:, m])
    v = np.concatenate(vals).astype(float)
    end = "2019-12-31"
    ss = [pd.Series(q[k], index=d) for k in ["s", "b"]]
    cs = []
    phi = []
    for s in ss:
        c = fit_seasonal(s.loc[:end], harmonics=3, trend=True)
        climate = ClimateScale(c, (s - c.predict(d)).loc[:end].std(ddof=0), {}, {}, end)
        cs.append(climate)
        phi.append(fit_decay(climate.state(s), end)[0])
    params = read(P / "anomaly_transfer/results/parameters.json")
    tr = d.year < 2020
    X = seasonal_design(d, d[0], 3, True)
    cycle = X @ np.linalg.lstsq(X[tr], v[tr], rcond=None)[0]
    pred = {}
    for h in [1, 7, 30]:
        origin = shift(v, h)
        for name, r in zip(
            ["source_ar1", "local_ar1", "anomaly_persistence", "climatology"],
            phi + [1, 0],
        ):
            pred[h, "grid_" + name] = (cycle + (origin - shift(cycle, h)) * r**h)[test]
            b = ss[1]
            a = cs[1].decode(cs[1].state(b).shift(h) * r**h)
            pred[h, "projected_" + name] = (origin + (a - b.shift(h)).values[:, None])[
                test
            ]
        pred[h, "raw_persistence"] = origin[test]
        for rep in ["raw", "seasonal_anomaly"]:
            src, dst = [design(s, None, c, rep, h, "sst") for s, c in zip(ss, cs)]
            for fam in ["ridge", "trees"]:
                hp = params[f"{rep}__{fam}__sst__h{h}__yellow_bohai"]["hyperparameter"]
                fit = fit_increment(*src, fam, hp, end)
                a = decode(fit.predict(*dst[:2]), cs[1], rep)
                pred[h, rep.replace("seasonal_", "") + "_" + fam] = (
                    origin + (a - b.shift(h)).values[:, None]
                )[test]
    return m, v[test], pred


def support():
    pred = {
        (int(k.split("_")[0]), k.split("_", 1)[1]): a
        for k, a in np.load(cache / "grid.npz").items()
        if "refit" not in k
    }
    return {"source": (q["a"], q["v"][test], pred), "east": east()}


def buoy(dom):
    obs = []
    for stamp in pd.period_range("2023-01", "2025-12", freq="M").strftime("%Y%m"):
        with np.load(cache / (stamp + ".npz")) as data:
            z = pd.DataFrame(dict(data))
        z["date"] = (
            pd.Timestamp("1981-01-01") + pd.to_timedelta(z.time.astype(float), unit="s")
        ).dt.normalize()
        z["temp"] = z.sst.astype(float) - 273.15
        z["passage"] = np.where(
            (z.sst_flags.astype(int) & 2) == 0, "nighttime", "daytime"
        )
        valid = (
            z.quality_level.eq(5)
            & z.platform_type.isin([2, 3, 4, 6, 8])
            & z.temp.between(-2, 35)
            & z.platform_id.str.strip().ne("")
            & ((z.sst_flags.astype(int) & 1) == 0)
            & z.date.dt.strftime("%Y%m").eq(stamp)
        )
        obs.append(z.loc[valid])
    z = pd.concat(obs, ignore_index=True)
    rows = []
    for name, (m, v, pred) in dom.items():
        dist, idx = nearest(m, z.lat, z.lon)
        from src.insitu import nearest_cells

        exact = [
            nearest_cells(u.lat.to_numpy(float), u.lon.to_numpy(float), yy[m], xx[m])
            for u in (z.iloc[j : j + 3000] for j in range(0, len(z), 3000))
        ]
        idx0 = idx
        idx, dist = [np.concatenate(arrays) for arrays in zip(*exact)]
        print(
            name,
            "nearest cell changed for accepted points",
            np.sum((dist <= 20) & (idx != idx0)),
        )
        if name == "source":
            exclude = dist <= 20
        ok = (dist <= 20) & ((~exclude) if name == "east" else True)
        valid = z.loc[ok].copy()
        valid["cell"] = idx[ok]
        if name == "east":
            valid[["date", "passage"]].rename(columns={"passage": "pass"}).to_csv(
                cache / "matched_buoy_points.csv", index=False
            )
        for passage, obs in valid.groupby("passage"):
            pos = dates.get_indexer(obs.date)
            assert min(pos) >= 0
            if passage == "nighttime":
                from robustness import check

                check(obs, pos, pred, name)
            print(
                name,
                passage,
                len(obs),
                obs.date.nunique(),
                len(obs.groupby(["platform_type", "platform_id"])),
                obs.duplicated(
                    ["platform_type", "platform_id", "time", "lon", "lat", "sst"]
                ).sum(),
            )
            for (h, key), p in pred.items():
                e = p[pos, obs.cell].astype(float) - obs.temp.values
                scores = equal_platform_daily(obs, e)
                rows.append(
                    [
                        name,
                        passage,
                        h,
                        key,
                        len(scores),
                        len(obs),
                        scores.mse.mean() ** 0.5,
                        scores.bias.mean(),
                        scores.mae.mean(),
                    ]
                )
    pd.DataFrame(
        rows, columns="domain passage h model n records rmse bias mae".split()
    ).to_csv(L / "buoys.csv", index=False)


def satellite(dom, period):
    rows = []
    counts = []
    for i, date in enumerate(dates):
        if (date.year == 2026) != (period == "2026"):
            continue
        path = cache / (str(date.date()) + ".npz")
        with np.load(path) as values:
            assert np.array_equal(values["lat"], yy[:, 0]) and np.array_equal(
                values["lon"], xx[0]
            )
            temp = values["SST"].astype(float)
            t = values["time"]
            clean = (temp >= -3) & (temp <= 35) & (t >= 0) & (t < 24)
            for k in ["land", "coast", "sea_ice", "noobs"]:
                clean &= values[k + "_mask"] == 0
        for name, (m, v, pred) in dom.items():
            w = np.cos(np.deg2rad(yy[m]))
            w /= w.sum()
            for j, ps in enumerate(["ascending", "descending"]):
                valid = clean[j, m]
                n = valid.sum()
                counts.append((name, date, ps, n, w[valid].sum()))
                if n < 20:
                    continue
                a = w[valid] / w[valid].sum()
                truth = temp[j, m][valid]
                diff = v[i, valid].astype(float) - truth
                for (h, key), p in pred.items():
                    e = p[i, valid].astype(float) - truth
                    u = e - diff
                    rows.append(
                        [
                            name,
                            date,
                            ps,
                            h,
                            key,
                            n,
                            a @ (e**2),
                            a @ abs(e),
                            a @ e,
                            a @ (u**2),
                            a @ (diff**2),
                            2 * a @ (diff * u),
                        ]
                    )
    pd.DataFrame(counts, columns="domain date passage n weight".split()).to_csv(
        L / ("coverage" + period + ".csv"), index=False
    )
    g = pd.DataFrame(
        rows,
        columns="domain date passage h model cells mse mae bias analysis discrepancy interaction".split(),
    )
    assert abs(g.mse - g.analysis - g.discrepancy - g.interaction).max() < 1e-10
    g.to_pickle(cache / ("daily" + period + ".pkl"))
    keys = ["domain", "passage", "h", "model"]
    scores = g.groupby(keys).agg(
        n=("date", "size"),
        cells=("cells", "sum"),
        rmse=("mse", lambda x: x.mean() ** 0.5),
        mae=("mae", "mean"),
        bias=("bias", "mean"),
        analysis=("analysis", "mean"),
        discrepancy=("discrepancy", "mean"),
        interaction=("interaction", "mean"),
    )
    scores.to_csv(L / ("sat" + period + ".csv"))
    infer = []
    for (name, h), r in g[g.passage == "descending"].groupby(["domain", "h"]):
        loss = r.pivot(index="date", columns="model", values="mse")
        if period == "2026":
            if name != "source":
                continue
            models = ["frozen_selected_projection"]
            bases = ["frozen_anomaly_projection"]
            seed = 20261009
        elif name == "source":
            models = ["eof_ar_increments", "eof_extra_trees", "eof_var_ridge"]
            bases = ["grid_anomaly_persistence"]
            seed = 20261010
        else:
            models = ["anomaly_ridge", "anomaly_trees"]
            bases = ["projected_source_ar1", "grid_source_ar1", "grid_climatology"]
            seed = 20261021
        for model in models:
            for base in bases:
                for block in [30, 60]:
                    row = dict(
                        domain=name,
                        h=h,
                        model=model,
                        base=base,
                        skill=1 - (loss[model].mean() / loss[base].mean()) ** 0.5,
                        **paired_block_inference(
                            loss[model], loss[base], block, 1999, seed
                        ),
                    )
                    if period == "2026":
                        ci = skill_interval(
                            loss[model] * 0,
                            np.sqrt(loss[model]),
                            np.sqrt(loss[base]),
                            block_days=block,
                            replicates=1000,
                            seed=20261004,
                        )
                        row.update(
                            original_lower=ci["skill_ci_lower"],
                            original_upper=ci["skill_ci_upper"],
                        )
                    infer.append(row)
    t = pd.DataFrame(infer)
    if period == "2026":
        t = pd.concat(
            [
                t,
                pd.read_csv(L / "regional_secondary.csv").assign(
                    domain="source", model="regional"
                ),
            ],
            ignore_index=True,
        )
    t["holm"] = t.groupby(
        ["domain", "bootstrap_block_days"]
    ).p_bootstrap_two_sided.transform(lambda x: multipletests(x, method="holm")[1])
    t.to_csv(L / ("inference" + period + ".csv"), index=False)
    if period != "2026":
        r = g[(g.domain == "source") & (g.passage == "descending") & (g.h == 30)]
        z = r.pivot(index="date", columns="model", values="mse")
        comp = []
        for k, mask in [
            ("all", z.index.year > 0),
            ("JJA", z.index.month.isin([6, 7, 8])),
        ] + [(str(y), z.index.year == y) for y in [2023, 2024, 2025]]:
            for base in ["eof_ar_increments", "grid_anomaly_persistence"]:
                x = z.loc[mask]
                comp.append(
                    [
                        k,
                        base,
                        len(x),
                        100 * (1 - np.sqrt(x.eof_extra_trees.mean() / x[base].mean())),
                    ]
                )
        pd.DataFrame(comp, columns=["period", "baseline", "n", "skill"]).to_csv(
            L / "direct.csv", index=False
        )


if __name__ == "__main__":
    dom = support()
    for job in sys.argv[1:]:
        if job == "buoy":
            buoy(dom)
        else:
            satellite(dom, job)
