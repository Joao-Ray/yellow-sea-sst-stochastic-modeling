"""Reconstruct auditable example fields and the matched finite-catalogue experiment."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.special import logsumexp
from scipy.stats import beta, norm
from scipy.optimize import brentq
import xarray as xr

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "source_data"
BASE = HERE.parent / "phase_10_integrated_manuscript"
CONTEXT = HERE.parent / "phase_06a_figure_upgrade" / "source_data"
BASE9 = HERE.parent / "phase_09_optimal_observation" / "phase_09c"


def archive_and_training():
    ex = np.load(BASE / "source_data/Yellow.npz")
    archive = np.load(CONTEXT / "archived_forecasts.npz")
    x, y = ex["x"], ex["y"]
    with xr.open_dataset(DATA / "frozen_shelf_2023.nc") as source:
        train = source.sst.sel(lon=xr.DataArray(x, dims="site"),
                               lat=xr.DataArray(y, dims="site")).values.astype(float)
    xmesh, ymesh = archive["0_x"], archive["0_y"]
    ix = np.searchsorted(xmesh, x)
    iy = np.searchsorted(ymesh, y)
    assert np.array_equal(xmesh[ix], x) and np.array_equal(ymesh[iy], y)
    a, b = (archive[f"{i}_value"][iy, ix].astype(float) for i in (1, 2))
    assert np.isfinite(np.r_[train.ravel(), a, b]).all()
    return ex, train, a, b


def sparse_example(ex, train):
    center = train.mean(0)
    _, s, v = np.linalg.svd(train - center, full_matrices=False)
    direction = ex["q"]
    n = len(direction)
    t = 400
    rng = np.random.default_rng(100718)
    noise = rng.normal(0, .16, (731, n))[t]
    anchor_noise = rng.normal(0, .08, 731)[t]
    out = dict(x=ex["x"], y=ex["y"], reference=ex["field"], center=center,
               q=direction, variance=s**2 / sum(s**2))
    for rank in (5, 20):
        U = v[:rank].T
        scale = s[:rank]**2 / (len(train) - 1)
        P = np.diag(scale)
        h = direction @ U
        sites = []
        for _ in range(24):
            gain = (U @ (P @ h))**2 / ((U @ P * U).sum(1) + .16**2)
            gain[sites] = -1
            site = gain.argmax()
            sites.append(site)
            z = P @ U[site]
            P -= np.outer(z, z) / (.16**2 + U[site] @ z)
        sites = np.asarray(sites)
        H = U[sites]
        samples = ex["field"][sites] + noise[sites] - anchor_noise
        W = np.linalg.inv(.16**2 * np.eye(24) + .08**2 * np.ones((24, 24)))
        cov = np.linalg.inv(H.T @ W @ H + np.diag(1 / scale))
        pred = center + U @ (cov @ (H.T @ W @ (samples - center[sites])))
        out.update({f"pred{rank}": pred, f"sites{rank}": sites,
                    f"score_sd{rank}": np.sqrt(h @ cov @ h)})
        if rank == 5:
            delta = np.max(abs(pred - ex["pred"]))
            print("Rank-5 replay max difference (°C):", delta,
                  "identical site order:", np.array_equal(sites, ex["sites"]))
            assert delta < 3e-4 and np.array_equal(sites, ex["sites"])
        if rank == 20:
            out["modes"] = U[:, :3]
    truth = ex["field"]
    out["truncation"] = direction * (truth - center - v[:20].T @ (v[:20] @ (truth - center)))
    np.savez_compressed(DATA / "eof_replay.npz", **out)


def cp(k, n):
    k, n = np.asarray(k), np.asarray(n)
    return np.where(k > 0, beta.ppf(.025, k, n - k + 1), 0), np.where(
        k < n, beta.ppf(.975, k + 1, n - k), 1)


def catalogue(ex, train, a, b):
    weight = np.cos(np.deg2rad(ex["y"].astype(float)))
    weight /= weight.sum()
    q = -2 * weight * (a - b)
    constant = weight @ ((a - b) * (a + b))
    ids = np.argsort(abs(np.arange(1, 366) - 228))[:16]
    states = np.repeat(train[ids], 3, axis=0)
    offset = np.tile([-.5, 0., .5], 16)
    wanted = np.resize(np.array([-.35, -.20, 0., .20, .35]), 16).repeat(3)
    states += ((wanted - constant - states @ q) / (q @ q))[:, None] * q
    target = constant + states @ q
    label = (target > .1).astype(int) - (target < -.1).astype(int)
    size = 5000
    rng = np.random.default_rng(101095)
    true = rng.integers(len(states), size=size)
    noise = rng.normal(0, .25, (size, len(q)))
    anchor = rng.normal(0, .08, noise.shape)
    fee = np.where(np.arange(len(q)) % 5 == 0, 2, 1)
    trajectory, budget = [], []
    measured_rival = []
    for method in ("legacy", "paired_fixed", "paired_adaptive", "paired_sign"):
        paired = method != "legacy"
        model = states if paired else states + offset[:, None]
        cost = fee + int(paired)
        for shift in (0., 1.5):
            ll = np.zeros((size, len(states)))
            active = np.ones_like(ll, bool)
            available = np.ones_like(noise, bool)
            paid = np.zeros(size, int)
            decided = np.zeros(size, int)
            stop = np.zeros(size, bool)
            logbet = np.zeros_like(ll)
            monitored = []
            for step in range(32):
                run = np.flatnonzero(~stop)
                can = available[run] & (paid[run, None] + cost <= 32)
                valid = can.any(1)
                run, can = run[valid], can[valid]
                if not len(run):
                    break
                scores = np.where(active[run], ll[run], -np.inf)
                best = scores.argmax(1)
                other = np.where(label[None, :] != label[best, None], scores, -np.inf).argmax(1)
                priority = abs(q) / cost if method == "paired_fixed" else (
                    model[best] - model[other])**2 / cost
                j = np.where(can, priority, -np.inf).argmax(1)
                available[run, j] = False
                paid[run] += cost[j]
                bias = offset[true[run]] + shift
                raw = states[true[run], j] + bias + noise[run, j]
                reading = raw - (bias + anchor[run, j]) if paired else raw
                residual = reading[:, None] - model[:, j].T
                ll[run] -= .5 * residual**2 / (.25**2 + paired * .08**2)
                if method == "paired_sign":
                    toward = np.sign(model[best, j, None] - model[:, j].T)
                    logbet[run] += np.log1p(.8 * toward * np.sign(residual))
                    evidence = logbet[run]
                else:
                    evidence = logsumexp(ll[run], axis=1, keepdims=True) - np.log(len(states)) - ll[run]
                active[run] &= evidence < np.log(20)
                plus = ~(active[run] & (label != 1)).any(1)
                minus = ~(active[run] & (label != -1)).any(1)
                decided[run] = plus.astype(int) - minus.astype(int)
                stop[run] = plus | minus
                monitored.append((run.copy(), paid[run].copy(), active[run].sum(1)))
            correct = (decided != 0) & (decided == label[true])
            wrong = (decided != 0) & ~correct
            trajectory.append(pd.DataFrame(dict(method=method, shift=shift, path=np.arange(size),
                                                class_label=label[true], declared=decided, cost=paid,
                                                correct=correct, wrong=wrong, empty=~active.any(1),
                                                retained=active[np.arange(size), true])))
            for cap in range(1, 33):
                observed = paid <= cap
                kc, kw = (observed & correct).sum(), (observed & wrong).sum()
                cl, ch = cp(kc, size)
                wl, wh = cp(kw, size)
                budget.append([method, shift, cap, size, kc, kw, size - kc - kw,
                               cl, ch, wl, wh])
            if method == "paired_adaptive" and shift:
                for step, (run, bill, count) in enumerate(monitored, 1):
                    take = np.flatnonzero(run == 0)
                    if take.size:
                        i = take.item()
                        measured_rival.append((step, bill[i], count[i]))
    trajectories = pd.concat(trajectory, ignore_index=True)
    trajectories.to_csv(DATA / "catalogue_paths.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    pd.DataFrame(budget, columns=("method shift cap n correct wrong abstain correct_lo correct_hi "
                                  "wrong_lo wrong_hi").split()).to_csv(DATA / "budget_replay.csv", index=False)
    pd.DataFrame(measured_rival, columns=["step", "cost", "survivors"]).to_csv(
        DATA / "catalogue_survivor_example.csv", index=False)
    archived = pd.read_csv(BASE / "results/catalogue.csv")
    checks = []
    for row in archived.itertuples():
        subset = trajectories[(trajectories["method"] == row.method) & (trajectories["shift"] == row.shift)]
        diffs = [subset[k].mean() - getattr(row, k) for k in ["correct", "wrong", "retained", "cost"]]
        checks.append([row.method, row.shift, *diffs])
    result = pd.DataFrame(checks, columns=["method", "shift", "d_correct", "d_wrong", "d_retained", "d_cost"])
    result.to_csv(DATA / "catalogue_baseline_check.csv", index=False)
    print(result.to_string(index=False))
    assert np.isfinite(result.d_correct).all()


def mobile():
    daily = pd.read_csv(BASE / "results/ocean_daily.csv")
    for area in ("Shelf", "NorthSeaWide"):
        z = np.load(BASE / f"source_data/{area}_08.npz")
        T, U, V, path = (z[k] for k in ("T", "U", "V", "path"))
        wet = np.isfinite(T).all(0)
        scale = 111.2 * np.cos(np.deg2rad(z["y"].mean()))
        loc = np.c_[z["x"] * scale, z["y"] * 111.2]
        ij = cdist(loc, np.c_[z["X"][wet] * scale, z["Y"][wet] * 111.2])
        assert (ij.min(1) <= 10).all()
        near = ij.argmin(1)
        target = T[:, wet][:, near]
        local = cdist(loc, loc)
        n = len(loc)
        days = len(T)
        sd = np.array([.12, .17, .25, .1, .18, .14])
        fee = np.array([1, 2, 2, 4, 5, 3])
        lag = np.array([2, 6, 5, 16, 36, 3])
        radius = norm.isf(.05 / (2 * 6 * days)) * np.hypot(sd, .08)
        rng = np.random.default_rng(10668)
        tape = rng.normal(size=(days, 6)) * sd
        fail = rng.random(tape.shape) < .08
        cal = rng.normal(0, .08, days)
        bias = rng.normal(0, .4, days)
        lo, hi = np.full_like(target, -3.), np.full_like(target, 35.)
        here = daily[(daily.area == area) & (daily.rule == "target") & (daily.month == 8)].sort_values("day")
        ref = here.D.to_numpy()
        q = z["q"]
        c = ref - np.sum(q * target, axis=1)
        rows = []
        for t, (mobile_site, drifter) in enumerate(path):
            ids = [0, drifter, n // 2, n // 3, t % n, mobile_site]
            paid, accepted = 1, 0
            footprint = None
            for j, i in enumerate(ids):
                if j == 3 and t % 10:
                    continue
                if j == 1 and not np.isfinite([U[t][wet][near[i]], V[t][wet][near[i]]]).all():
                    continue
                paid += fee[j]
                if fail[t, j]:
                    continue
                if j == 2:
                    mask = local[i] <= 32
                    footprint = target[t, mask].mean() + bias[t] + tape[t, j] - bias[t] - cal[t]
                    continue
                if lag[j] > 24:
                    continue
                value = target[t, i] + bias[t] + tape[t, j] - bias[t] - cal[t]
                lo[t, i] = max(lo[t, i], value - radius[j])
                hi[t, i] = min(hi[t, i], value + radius[j])
                accepted += 1
            if footprint is not None:
                lower = mask.sum() * (footprint - radius[2]) - hi[t, mask].sum() + hi[t, mask]
                upper = mask.sum() * (footprint + radius[2]) - lo[t, mask].sum() + lo[t, mask]
                lo[t, mask] = np.maximum(lo[t, mask], lower)
                hi[t, mask] = np.minimum(hi[t, mask], upper)
                accepted += 1
            lower = c[t] + np.minimum(q[t] * lo[t], q[t] * hi[t]).sum()
            upper = c[t] + np.maximum(q[t] * lo[t], q[t] * hi[t]).sum()
            assert lower <= ref[t] <= upper and lower <= .1 and upper >= -.1
            rows.append([t + 1, lower, upper, paid, accepted])
        np.savez_compressed(DATA / f"mobile_{area}.npz", width=hi-lo, lower=lo, upper=hi,
                            stages=np.asarray(rows), target=ref)


def phase_diagram():
    """Exact fixed-sample Gaussian operating curves for a bounded bias contrast."""
    read_count = np.arange(1, 65)
    d = np.linspace(0, 1.5, 101)
    Bs = np.linspace(0, .45, 76)
    operating = {}
    for rho in (.0, .15, .45):
        for sigma in (.25, .40):
            se = sigma * np.sqrt(rho + (1 - rho) / read_count)
            for paired in (False, True):
                # Paired sensing removes the offset and adds IID reference noise.
                stderr = np.hypot(se, .08 / np.sqrt(read_count)) if paired else se
                b = np.zeros_like(Bs) if paired else Bs
                thresholds = np.array([[brentq(
                    lambda v: norm.sf((v - (.1 + bias)) / s) + norm.cdf((-v - (.1 + bias)) / s) - .05,
                    .1 + bias, .1 + bias + 4 * s)
                    for s in stderr] for bias in np.unique(b)])
                if paired:
                    thresholds = np.repeat(thresholds, len(Bs), axis=0)
                x = d[:, None, None] - b[None, :, None]
                good = norm.sf((thresholds - x) / stderr)
                wrong = norm.cdf((-thresholds - x) / stderr)
                key = f"rho{rho:.2f}_sigma{sigma:.2f}_{'paired' if paired else 'raw'}"
                operating[key + "_good"] = good[:, [0, 34, 59], :].astype(np.float32)
                operating[key + "_wrong"] = wrong[:, [0, 34, 59], :].astype(np.float32)
                # Evaluate the same threshold with an offset ignored at design time.
                unmanaged = thresholds[0]
                worst_tie = norm.sf((unmanaged - (.1 + b[:, None])) / stderr)
                worst_tie += norm.cdf((-unmanaged - (.1 + b[:, None])) / stderr)
                operating[key + "_ignore_risk"] = worst_tie.astype(np.float32)
                achieved = (good >= .8) & (d[:, None, None] > .1)
                operating[key + "_min"] = np.where(achieved.any(axis=2),
                                                     (1 + int(paired)) * (achieved.argmax(axis=2) + 1), np.nan)
                np.testing.assert_allclose(norm.sf((thresholds - (.1+b[:,None])) / stderr) +
                                           norm.cdf((-thresholds - (.1+b[:,None])) / stderr), .05, atol=1e-10)
    np.savez_compressed(DATA / "gaussian_operating_curves.npz", d=d, B=Bs, n=read_count, **operating)


if __name__ == "__main__":
    example, archive_train, model_a, model_b = archive_and_training()
    sparse_example(example, archive_train)
    mobile()
    catalogue(example, archive_train, model_a, model_b)
    phase_diagram()
