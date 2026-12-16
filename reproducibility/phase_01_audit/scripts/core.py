from sources import *
import xarray as xr, numpy as np, pandas as pd
from shapely.geometry import shape
from src.data.marine_boundary import grid_mask
from src.validation import freeze_models, score_holdout, frozen_means
from src.models.spatial import fit_spatial_candidates
from src.models.spatial_benchmarks import (
    load_spatial,
    project_modes,
    shift,
    fit_var,
    fit_trees,
    reconstruct,
    seasonal_design,
)
from src.evaluation.publication_stats import paired_block_inference

L = A / "logs"
f = read(P / "validation/frozen_protocol.json")
cfg = read(H / "configs/publication.json")


def cube():
    fields = []
    for i in range(200):
        with xr.open_dataset(cache / str(i)) as ds:
            x = ds.sst.sel(lat=slice(31, 42), lon=slice(117, 128)).load()
            assert (
                x.units == "degC"
                and np.array_equal(x.lat, f["spatial_mask"]["lat"])
                and np.array_equal(x.lon, f["spatial_mask"]["lon"])
            )
            fields.append(x)
    x = xr.concat(fields, "time")
    dates = x.time.to_index()
    assert dates.equals(pd.date_range("2010-01-01", "2026-08-31"))
    masks = []
    for i in [1947, 1946]:
        feature = read(cache / str(i))["features"][0]
        assert int(feature["properties"]["mrgid"]) == 2356 + i
        m = grid_mask(shape(feature["geometry"]), x.lat, x.lon).values & np.isfinite(
            x.values[0]
        )
        masks.append(m)
    a, b = masks
    y, z = np.meshgrid(
        x.lat.values.astype(float), x.lon.values.astype(float), indexing="ij"
    )
    assert (
        set(zip(y[a], z[a])) == set(map(tuple, f["spatial_mask"]["selected_cells"]))
        and not (a & b).any()
    )

    def weights(mask):
        w = np.cos(np.deg2rad(y[mask]))
        return w / w.sum()

    v = x.values[:, a | b]
    assert np.isfinite(v).all() and v.min() >= -3 and v.max() <= 45
    print(
        "dates,grid,min,max,cells",
        x.shape,
        v.min(),
        v.max(),
        a.sum(),
        b.sum(),
        x.attrs.get("dataset"),
    )
    return (
        dates,
        x.values[:, a],
        weights(a),
        a,
        x.values[:, b].astype(float) @ weights(b),
    )


def regional(d, v, w):
    s = pd.Series(v.astype(float) @ w, index=d)
    refit = freeze_models(s, f["design"], read(H / "configs/research.json"))
    print("selection", refit["selected_methods"], f["selected_methods"])
    for label, model in [("refit", refit), ("frozen", f)]:
        m, p, c = score_holdout(s, model)
        print(label, m[["model", "rmse", "rmse_skill_vs_persistence"]])
        m.to_csv(L / (label + ".csv"), index=False)
        c.to_csv(L / (label + "_ci.csv"), index=False)
    tests = []
    for h, g in p.groupby("horizon_days"):
        e = (
            g.pivot(index="date", columns="model", values="predicted_sst_celsius")
            .sub(s, axis=0)
            .dropna()
        )
        loss = e**2
        diff = loss.persistence - loss[model["selected_methods"][str(h)]]
        for block in [30, 60]:
            tests.append(
                dict(
                    h=h,
                    acf1=diff.autocorr(),
                    acf7=diff.autocorr(7),
                    acf30=diff.autocorr(30),
                    **paired_block_inference(
                        loss[model["selected_methods"][str(h)]],
                        loss.persistence,
                        block,
                        1999,
                        cfg["random_seed"],
                    ),
                )
            )
    pd.DataFrame(tests).to_csv(L / "regional_secondary.csv", index=False)
    return s


def spatial(d, v, w, s):
    old = load_spatial(P / "submission/results/spatial_parameters.json")
    sp, sel = fit_spatial_candidates(v.astype(float), d, w, cfg)
    print(
        "EOF",
        sp.rank,
        sp.order,
        sp.trend,
        sp.variance_fraction,
        sel.selection_rmse.min(),
        abs(sp.basis - old.basis).max(),
    )
    sel.to_csv(L / "eof_selection.csv", index=False)
    params = read(P / "confirmation/results/benchmark_parameters.json")
    tr = d.year < 2020
    cycle, anomaly, scores = project_modes(v, d, old)
    var = fit_var(scores[tr], params["var"]["order"], params["var"]["alpha"])
    X = seasonal_design(d, d[0], 3, False)
    clim = X @ np.linalg.lstsq(X[tr], v[tr], rcond=None)[0]
    rows = []
    pred = {}
    for h in (1, 7, 30):
        t = params["trees"][str(h)]
        k = t["hyperparameters"]
        tree = fit_trees(
            scores,
            d,
            "2019-12-31",
            h,
            t["feature_lags"],
            k["min_samples_leaf"],
            k["max_features"],
            k["n_estimators"],
            k["random_state"],
        )
        means = frozen_means(s, f, h)
        origin = shift(v, h)
        models = {
            "grid_anomaly_persistence": origin.astype(float) + clim - shift(clim, h),
            "grid_raw_persistence": origin,
            "eof_ar_increments": old.predict(v.astype(float), d, h),
            "refit_eof": sp.predict(v.astype(float), d, h),
            "eof_extra_trees": reconstruct(
                cycle, anomaly, scores, tree.predict(scores, d), old, h
            ),
            "eof_var_ridge": reconstruct(
                cycle, anomaly, scores, var.predict(scores, h), old, h
            ),
        }
        for name, key in [
            ("frozen_selected_projection", f["selected_methods"][str(h)]),
            ("frozen_anomaly_projection", "persistence"),
        ]:
            models[name] = origin + (means[key] - s.shift(h)).values[:, None]
        for name, y in models.items():
            pred[f"{h}_{name}"] = y[d.year >= 2023].astype("f4")
            for period, mask in [
                ("2023-2025", (d.year >= 2023) & (d.year <= 2025)),
                ("2026-Jan-Aug", d.year == 2026),
            ]:
                e = y[mask].astype(float) - v[mask]
                mse = (e**2 @ w).mean()
                rows.append(
                    dict(
                        period=period,
                        horizon_days=h,
                        model=name,
                        n_days=len(e),
                        rmse=mse**0.5,
                        mse=mse,
                        mae=(abs(e) @ w).mean(),
                        bias=(e @ w).mean(),
                    )
                )
    pd.DataFrame(rows).to_csv(L / "grid.csv", index=False)
    np.savez(cache / "grid.npz", **pred)


if __name__ == "__main__":
    d, v, w, a, b = cube()
    s = regional(d, v, w)
    np.savez(cache / "cube.npz", d=d.values, v=v, w=w, a=a, b=b, s=s.values)
    spatial(d, v, w, s)
