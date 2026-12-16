"""Common archive protocol, interval evaluation and native-grid diagnostics."""

import os
import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from src.statistics.partial_identification import lens, tie_radius
from src.statistics.bootstrap_inference import draws

P4 = Path("../phase_04_validation").resolve()
ROOT = Path.cwd()
os.chdir(P4)
sys.path.insert(0, str(P4 / "scripts"))
import transfer as tr

os.chdir(ROOT)
W = Path(os.environ["W"])
Z = dict(np.load(W / "fields.npz"))
DATES = pd.DatetimeIndex(Z["dates"])


def yellow_ostia():
    meta = json.load(open(W / "ostdata.meta"))["metadata"]
    time = np.concatenate(
        [tr.decode(W / f"ost_time_{k}", meta, "time") for k in (0, 1)]
    )[:16344]
    j = (
        pd.to_datetime(time, origin="1981-01-01", unit="s")
        .normalize()
        .get_indexer(DATES)
        - 14850
    )
    assert j.min() >= 0
    iy = np.rint((Z["lat"] + 90) / 0.05 - 0.5).astype(int)
    ix = np.rint((Z["lon"] + 180) / 0.05 - 0.5).astype(int)
    S = np.full_like(Z["O"], np.nan)
    for a, b in set(zip(iy // 16, ix // 16)):
        p = W / f"ost_analysed_sst_5.{a}.{b}"
        if p.exists():
            use = (iy // 16 == a) & (ix // 16 == b)
            S[:, use] = (
                tr.decode(p, meta, "analysed_sst")[j][:, iy[use] % 16, ix[use] % 16]
                - 273.15
            )
    return S


def common():
    keep = tr.days.year >= 2023
    yellow = np.vstack([tr.yellow(y)[:, Z["m"]] for y in range(2019, 2026)])
    S = yellow_ostia()
    zones = {"Yellow–Bohai": (yellow, Z["lat"], Z["lon"], S)}
    for name in tr.cfg["new"]:
        z, lat, lon = tr.tile(name)
        zones[name] = (z, lat, lon, tr.ost(lat, lon))
    unshifted = tr.features
    rows = []
    outputs = {}
    index = draws(len(DATES), 60, 4999, 51731)
    for delay in (0, 16):

        def features(data, scaled):
            a, x, mu, sigma = unshifted(data, scaled)
            if delay:
                x[:, :, :3] = np.roll(x[:, :, :3], delay, axis=0)
                x[:76, :, :3] = np.nan
            return a, x, mu, sigma

        tr.features = features
        # Source-only feature rows begin at 76 days in both age arms, ensuring matched fits.
        saved_fit = tr.fit
        from sklearn.linear_model import Ridge
        from sklearn.ensemble import ExtraTreesRegressor

        def fit(z, scaled):
            a, x, _, _ = features(z, scaled)
            selection = (tr.days[: len(z)].year <= 2021) & (np.arange(len(z)) >= 76)
            x, y = x[selection].reshape(-1, 5), a[selection].ravel()
            ids = np.linspace(0, len(y) - 1, min(len(y), 20000), dtype=int)
            models = (
                Ridge(alpha=1),
                ExtraTreesRegressor(
                    n_estimators=64,
                    min_samples_leaf=20,
                    max_features=1.0,
                    random_state=41602,
                ),
            )
            return [m.fit(x[ids], y[ids]) for m in models]

        source = [fit(yellow, scaled) for scaled in (False, True)]
        for region, (z, lat, lon, ost) in zones.items():
            for mode in ("direct", "scaled", "local"):
                _, x, mu, sigma = features(z, mode != "direct")
                estimators = (
                    fit(z, True) if mode == "local" else source[mode == "scaled"]
                )
                B, A = [
                    m.predict(x[keep].reshape(-1, 5)).reshape(z[keep].shape) * sigma
                    + mu
                    for m in estimators
                ]
                y = z[keep]
                targets = [("OISST", y, y), ("OSTIA-common", y, ost)]
                if region == "Yellow–Bohai":
                    targets.append(("RSS-common", y, Z["A"]))
                if not delay:
                    outputs[region + "/" + mode] = (lat, lon, y, ost, B, A)
                for label, O, S in targets:
                    valid = np.isfinite(S)
                    w = np.cos(np.deg2rad(lat)) * valid
                    weight = w.sum(1)
                    w /= np.where(weight > 0, weight, np.nan)[:, None]

                    def mean(x):
                        return np.sum(np.nan_to_num(x) * w, axis=1)

                    u, v = mean((B - O) ** 2), mean((A - O) ** 2)
                    d = u - v
                    alt = mean((B - S) ** 2 - (A - S) ** 2)
                    boot = np.nanmean(d[index], axis=1)
                    dbar = np.nanmean(d)
                    p = (1 + (abs(boot - boot.mean()) >= abs(dbar)).sum()) / (
                        1 + len(index)
                    )
                    G, R = [np.sqrt(np.nanmean(mean(x * x))) for x in [B - A, O - S]]
                    am = np.nanmean(alt)
                    lo, hi = (
                        [np.nan] * 2
                        if R == 0
                        else lens(dbar, am, G, R, 0.55 * R, 0.55 * R)
                    )
                    rt = np.nan if R == 0 else tie_radius(dbar, am, G, R)
                    rows.append(
                        [
                            region,
                            mode,
                            delay,
                            label,
                            len(lat),
                            np.isfinite(d).sum(),
                            valid.mean(),
                            dbar,
                            am,
                            np.sqrt(np.nanmean(u)),
                            np.sqrt(np.nanmean(v)),
                            *np.quantile(boot, [0.025, 0.975]),
                            p,
                            G,
                            R,
                            lo,
                            hi,
                            rt,
                        ]
                    )
    tr.features = unshifted
    result = pd.DataFrame(
        rows,
        columns="region mode aging support cells days cell_fraction D D_alt RMSE_ridge RMSE_tree CI_lo CI_hi p G R ID_lo ID_hi tie".split(),
    )
    result.to_csv("results/regions.csv", index=False)
    maps = {}
    for key, data in outputs.items():
        for nm, v in zip("lat lon O S B A".split(), data):
            maps[key.replace("/", "_") + "_" + nm] = (
                v if nm in {"lat", "lon"} else np.nanmean(v, 0)
            )
        maps[key.replace("/", "_") + "_D"] = np.nanmean(
            (data[4] - data[2]) ** 2 - (data[5] - data[2]) ** 2, 0
        )
    np.savez_compressed(W / "phase5_regions.npz", **maps)
    return S


def extremes():
    climatology = np.load(W / "clim.npz")["mu"]
    date_class = (
        pd.to_datetime("2000-" + DATES.strftime("%m-%d")).day_of_year.to_numpy() - 1
    )
    historic = []
    for y in range(1991, 2021):
        d, lat, lon, sst = tr.read(W / f"hist{y}.nc")
        values = sst[
            :,
            abs(lat[:, None] - Z["lat"]).argmin(0),
            abs(lon[:, None] - Z["lon"]).argmin(0),
        ]
        historic.append(
            (
                pd.to_datetime("2000-" + d.strftime("%m-%d")).day_of_year.to_numpy()
                - 1,
                values,
            )
        )
    classes, values = [np.concatenate(x) for x in zip(*historic)]
    q = np.stack(
        [
            np.quantile(
                values[abs((classes - k + 183) % 366 - 183) <= 5], [0.1, 0.9], axis=0
            )
            for k in range(366)
        ]
    )
    q = uniform_filter1d(q, 31, axis=0, mode="wrap")[date_class]
    masks = {}
    for name, flags in [("cold", Z["O"] < q[:, 0]), ("warm", Z["O"] > q[:, 1])]:
        result = np.zeros_like(flags)
        for j in range(flags.shape[1]):
            runs = np.flatnonzero(np.diff(np.r_[False, flags[:, j], False])).reshape(
                -1, 2
            )
            merged = []
            for a, b in runs:
                if b - a < 5:
                    continue
                if merged and a - merged[-1][1] <= 2:
                    merged[-1][1] = b
                else:
                    merged.append([a, b])
            for a, b in merged:
                result[a:b, j] = True
        masks[name] = result
    O, T = Z["O"], Z["T"]
    err = abs(T - O)
    learn = DATES.year == 2023
    cal = DATES.year == 2024
    test = DATES.year == 2025
    season = DATES.month.to_numpy() % 12 // 3
    anomaly = T - climatology
    group = np.digitize(anomaly, [-1, 1])
    lo_scale = np.maximum(np.quantile(err[learn], 0.80, axis=0), 0.15)
    factors = np.ones((4, 3))
    for s in range(4):
        for g in range(3):
            flag = (learn & (season == s))[:, None] & (group == g)
            r = (err / lo_scale)[flag]
            if len(r):
                factors[s, g] = (len(r) * np.quantile(r, 0.8) + 600) / (len(r) + 600)
    scale = lo_scale * factors[season[:, None], group]

    def calibrate(x):
        # Finite-sample rank convention. Event-wise guarantees require exchangeability,
        # which is not assumed for this retrospective blocked time split.
        k = min(len(x) - 1, int(np.ceil((len(x) + 1) * 0.95)) - 1)
        return np.sort(x, axis=0)[k]

    fixed = np.broadcast_to(calibrate(err[cal]), err.shape)
    seasonal = np.stack([calibrate(err[cal & (season == s)]) for s in range(4)])[season]
    adaptive = scale * calibrate((err / scale)[cal])
    rows = []
    maps = {
        "cold_fraction": masks["cold"][test].mean(0),
        "warm_fraction": masks["warm"][test].mean(0),
    }
    for label, rad in [
        ("fixed", fixed),
        ("seasonal", seasonal),
        ("adaptive", adaptive),
    ]:
        captured = err <= rad
        for name, m in [
            ("all", np.ones_like(O, dtype=bool)),
            ("summer", np.broadcast_to((season == 2)[:, None], O.shape)),
            *masks.items(),
        ]:
            used = test[:, None] & m
            score = 2 * rad + 40 * np.maximum(err - rad, 0)
            rows.append(
                [
                    label,
                    name,
                    int(used.sum()),
                    captured[used].mean(),
                    2 * rad[used].mean(),
                    score[used].mean(),
                ]
            )
        n = masks["cold"][test].sum(0)
        maps["cold_" + label] = np.where(
            n >= 5, (captured & masks["cold"])[test].sum(0) / np.maximum(1, n), np.nan
        )
        maps["width_" + label] = 2 * rad[test].mean(0)
    pd.DataFrame(
        rows, columns="method event cell_days coverage width interval_score".split()
    ).to_csv("results/intervals.csv", index=False)
    np.savez_compressed(W / "phase5_events.npz", **maps)


def marine():
    q = dict(np.load(W / "marine.npz"))
    T = q["temp"]
    M = q["M"]
    dates = pd.date_range("2023-01-01", periods=36, freq="MS") + pd.Timedelta(days=14)
    dt = np.array((dates[2:] - dates[:-2]).days)
    storage = (T[2:] - T[:-2]) / dt[:, None, None]
    adv = q["adv"][1:-1]
    # Necessary effective input for this surface proxy, not an observed net flux.
    eff = (storage - adv) * 1025 * 3990 * M[1:-1] / 86400
    iy, ix = np.where(
        (q["Y"] > 33.5) & (q["Y"] < 38.5) & (q["X"] > 120) & (q["X"] < 125.5)
    )
    rows = []
    for j, date in enumerate(dates[1:-1]):
        b = q["bottom"][j + 1, iy, ix]
        d = q["dr"][j + 1, iy, ix]
        ok = np.isfinite(b + d)
        select = (b <= 10) & (d >= 1) & ok
        rows.append(
            [
                str(date.date()),
                ok.sum(),
                select.sum(),
                np.nanmean(storage[j, iy, ix]),
                np.nanmean(adv[j, iy, ix]),
                np.nanmedian(eff[j, iy, ix]),
            ]
        )
    pd.DataFrame(
        rows,
        columns="month eligible cold_stratified storage_degC_day advection_degC_day effective_flux_W_m2".split(),
    ).to_csv("results/marine.csv", index=False)
    np.savez_compressed(W / "phase5_physics.npz", storage=storage, eff=eff)


if __name__ == "__main__":
    common()
    extremes()
    marine()
