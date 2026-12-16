"""Use historical implementation at 99aaaec, no hyperparameter selection here."""

from base import *
import subprocess

assert (
    subprocess.check_output(
        ["git", "-C", str(H), "rev-parse", "HEAD"], text=True
    ).strip()
    == "99aaaec4fee5c34b41f60ef784875830dbf44a1a"
)
sys.path.insert(0, str(H))
from src.models.spatial_benchmarks import (
    load_spatial,
    project_modes,
    shift,
    fit_var,
    fit_trees,
    reconstruct,
    seasonal_design,
)
from src.validation import frozen_means
from src.insitu import nearest_cells

q = np.load(C / "cube.npz")
d = pd.DatetimeIndex(q["d"])
assert d.equals(pd.date_range("2010-01-01", "2026-08-31")) and dates.equals(
    d[d.year >= 2023]
)
v = q["v"]
np.testing.assert_array_equal(v[-len(O) :], O)
obs = []
for stamp in pd.period_range("2023-01", "2025-12", freq="M").strftime("%Y%m"):
    a = pd.DataFrame(dict(np.load(C / (stamp + ".npz"))))
    a["utc"] = pd.Timestamp("1981-01-01") + pd.to_timedelta(
        a.time.astype(float), unit="s"
    )
    a["date"] = a.utc.dt.normalize()
    a["temp"] = a.sst.astype(float) - 273.15
    good = (
        a.quality_level.eq(5)
        & a.platform_type.isin([2, 3, 4, 6, 8])
        & a.temp.between(-2, 35)
        & a.platform_id.str.strip().ne("")
        & ((a.sst_flags.astype(int) & 3) == 0)
        & a.date.dt.strftime("%Y%m").eq(stamp)
    )
    obs.append(a.loc[good])
a = pd.concat(obs, ignore_index=True)
ix, dist = [
    np.concatenate(t)
    for t in zip(
        *(
            nearest_cells(g.lat.to_numpy(float), g.lon.to_numpy(float), lat, lon)
            for g in [a.iloc[j : j + 2000] for j in range(0, len(a), 2000)]
        )
    )
]
a["cell"] = ix
a["dist"] = dist
a["day"] = dates.get_indexer(a.date)
a = a[a.dist <= 20].copy()
a["platform"] = a.platform_type.astype(str) + "_" + a.platform_id
a["weight"] = (
    1
    / a.groupby(["day", "platform"]).day.transform("size")
    / a.groupby("day").platform.transform("nunique")
)
a.to_pickle(P / "buoy.pkl")
assert len(a) == 124481 and a.day.nunique() == 1036
print("matched iQuam", len(a), a.platform.nunique(), flush=True)
f = read(H / "paper/validation/frozen_protocol.json")
params = read(H / "paper/confirmation/results/benchmark_parameters.json")
sp = load_spatial(H / "paper/submission/results/spatial_parameters.json")
tr = d.year < 2020
cycle, anom, scores = project_modes(v, d, sp)
var = fit_var(scores[tr], params["var"]["order"], params["var"]["alpha"])
X = seasonal_design(d, d[0], 3, False)
cl = X @ np.linalg.lstsq(X[tr], v[tr], rcond=None)[0]
r = v[tr] - cl[tr]
phi = (r[1:] * r[:-1]).sum(0) / (r[:-1] ** 2).sum(0)
assert max(abs(phi)) < 1
grid = np.load(C / "grid.npz")
s = pd.Series(q["s"], index=d)
records = []
losses = []
audit = []
for step in sorted(set(h + l for h in leads for l in lags)):
    combos = [(h, l) for h in leads for l in lags if h + l == step]
    h = combos[0][0]
    t = params["trees"][str(h)]
    k = t["hyperparameters"]
    assert all(params["trees"][str(j)]["hyperparameters"] == k for j in leads)
    tree = fit_trees(
        scores,
        d,
        "2019-12-31",
        step,
        t["feature_lags"],
        k["min_samples_leaf"],
        k["max_features"],
        k["n_estimators"],
        k["random_state"],
    )
    origin = shift(v, step)
    delta = (
        frozen_means(
            s, {**f, "selected_methods": {str(step): "ridge_harmonic_trend"}}, step
        )["ridge_harmonic_trend"]
        - s.shift(step)
    ).values
    pred = dict(
        Persistence=origin,
        AP=origin + cl - shift(cl, step),
        GridAR1=cl + (origin - shift(cl, step)) * phi**step,
        EOF=sp.predict(v.astype(float), d, step),
        VAR=reconstruct(cycle, anom, scores, var.predict(scores, step), sp, step),
        Ridge=origin + delta[:, None],
        Tree=reconstruct(cycle, anom, scores, tree.predict(scores, d), sp, step),
        Clim=cl,
    )
    assert len(d[tr]) - step - max(t["feature_lags"]) == tree.n_training
    if step in leads:
        for key, hist in [
            ("AP", "grid_anomaly_persistence"),
            ("Tree", "eof_extra_trees"),
            ("EOF", "eof_ar_increments"),
            ("VAR", "eof_var_ridge"),
        ]:
            assert np.array_equal(
                pred[key][-len(O) :].astype("f4"), grid[f"{step}_{hist}"]
            )
    if step in leads or step == 46:
        np.savez(
            P / f"f{step}.npz",
            **{k: p[d.year >= 2022].astype("f4") for k, p in pred.items()},
        )
    audit.append(
        dict(
            age=step,
            train_end="2019-12-31",
            first_label=str(d[step + max(t["feature_lags"])].date()),
            n=tree.n_training,
            seed=k["random_state"],
            phi_min=min(phi),
            phi_max=max(phi),
            first_input=str((dates[0] - pd.Timedelta(days=step)).date()),
        )
    )
    for model, p in pred.items():
        u = p[-len(O) :].astype("f4").astype(float)
        assert np.isfinite(u).all()
        eb = u[a.day, a.cell] - a.temp.values
        fields = {}
        for product, e, ws in [
            ("O_full", u - O, np.broadcast_to(w, O.shape)),
            ("O_match", u - O, W),
            ("A", u - S, W),
            ("iQuam", eb, None),
        ]:

            def agg(value):
                if product == "iQuam":
                    return (
                        pd.Series(value * a.weight.values, index=a.day)
                        .groupby(level=0)
                        .sum()
                        .reindex(np.arange(len(O)))
                        .values
                    )
                return daily(value, ws)

            mse = agg(e**2)
            mae = agg(abs(e))
            bias = agg(e)
            for j, l in combos:
                if model in ["Tree", "EOF", "AP"]:
                    losses.append(
                        pd.DataFrame(
                            dict(
                                h=j,
                                delay=l,
                                model=model,
                                product=product,
                                date=dates,
                                mse=mse,
                            )
                        )
                    )
                for era, ind in [("2023-25", dev), ("2026", ~dev)]:
                    keep = ind & np.isfinite(mse)
                    if not keep.any():
                        continue
                    records.append(
                        dict(
                            h=j,
                            delay=l,
                            age=step,
                            era=era,
                            model=model,
                            product=product,
                            n=keep.sum(),
                            rmse=np.sqrt(mse[keep].mean()),
                            mse=mse[keep].mean(),
                            mae=mae[keep].mean(),
                            bias=bias[keep].mean(),
                        )
                    )
    print("age", step, combos, tree.n_training, flush=True)
df = pd.DataFrame(records)
g = df.groupby(["era", "product", "h", "delay"])
df["rank"] = g.rmse.rank()
df["skill_pct"] = 100 * (1 - df.rmse / g.rmse.transform("first").values)
assert (df[df.model == "Persistence"].skill_pct.abs() < 1e-10).all()
df["skill_vs_AP_pct"] = 100 * (
    1
    - df.rmse
    / df.where(df.model == "AP")
    .rmse.groupby([df[x] for x in ["era", "product", "h", "delay"]])
    .transform("max")
)
assert df.groupby(["era", "product"]).n.nunique().max() == 1
save(df, "DELAY_SENSITIVITY_RESULTS")
save(audit, "training")
pd.concat(losses).to_csv(
    L / "delay_daily.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}
)
