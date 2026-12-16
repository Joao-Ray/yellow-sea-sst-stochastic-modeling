"""Known-law stress test. All temperatures in this file are simulated."""

from types import SimpleNamespace
import numpy as np, pandas as pd, json, os, time, sys
from pathlib import Path
from scipy.signal import lfilter
from scipy.stats import norm, t

cfg = json.load(open("MONTE_CARLO_DESIGN.json"))


def ci(p, n):
    z = norm.ppf(0.975)
    a = 1 + z * z / n
    b = (p + z * z / (2 * n)) / a
    h = z / a * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return np.sqrt(p * (1 - p) / n), max(0, b - h), min(1, b + h)


def lens(x, y, R, a, b):
    # unit slope. Optimize in the plane of the proxy separation and contrast.
    r = np.maximum(R, 1e-14)
    v = np.clip((y - x) / r, -1, 1)
    u = (a * a - b * b + r * r) / (2 * r)
    h = np.sqrt(np.maximum(0, a * a - u * u))

    def end(s):
        p = x + u * v + s * h * np.sqrt(np.maximum(0, 1 - v * v))
        return np.where(
            a * a + r * r - 2 * s * a * r * v <= b * b,
            x + s * a,
            np.where(b * b + r * r + 2 * s * b * r * v <= a * a, y + s * b, p),
        )

    return end(-1), end(1), R > a + b


def generate(c, rng, n, delta):
    nt = 12 * c.years
    ix = np.arange(8)
    chol = np.linalg.cholesky(np.exp(-abs(ix[:, None] - ix) * 40 / c.km))

    def z(m):
        z = rng.standard_normal((n, m, 8))
        if c.noise == "t5":
            z *= np.sqrt(3 / rng.chisquare(5, (n, m, 1)))
        if c.noise == "mixture":
            z *= np.where(rng.random((n, m, 1)) < 0.05, 5.0, 1.0) / np.sqrt(2.2)
        z = z @ chol.T
        z[:, 1:] *= np.sqrt(1 - c.phi**2)
        return lfilter([1], [1, -c.phi], z, axis=1)

    def errors(m):
        u, v = z(m), z(m)
        scale = c.sigma * (0.8 + 0.4 * ix / 7)
        return c.bias + scale * u, 0.55 * c.bias + 1.35 * scale * (
            c.corr * u + np.sqrt(1 - c.corr**2) * v
        )

    a = z(nt)
    if c.noise == "bounded":
        a = np.tanh(a)
    amp = {1: 0.22, 7: 0.45, 30: 0.75}[c.h]
    L = 16 + 7 * np.cos(np.arange(nt)[:, None] * np.pi / 6) + 0.15 * ix
    T = L + amp * a
    B = L + delta + 0.25
    A = L + delta - 0.25
    o, s = errors(nt)

    def d(y):
        return (B - y) ** 2 - (A - y) ** 2

    truth = d(T).mean((1, 2))
    p = c.cover
    if c.mask == "MAR":
        p = p + 0.25 * (ix / 3.5 - 1)
    if c.mask == "MNAR":
        p = p + 0.24 * np.tanh(a + o - c.bias)
    if c.mask == "zero":
        p = (ix < 4).astype(float)
    ok = rng.random(a.shape) < p
    count = ok.sum((1, 2))
    assert count.min() > 0

    def stats(u):
        sums = (u * ok).sum(2)
        v = sums.sum(1) / count
        resid = (sums - ok.sum(2) * v[:, None]) / count[:, None]

        def sd(h):
            y = resid.reshape(n, -1, h).sum(2)
            return np.sqrt((y * y).sum(1) * y.shape[1] / (y.shape[1] - 1))

        return v, sd(1), sd(3), sd(12), resid

    x, se, block, year, rx = stats(d(T + o))
    y, _, _, year2, ry = stats(d(T + s))
    r2, _, _, yr, _ = stats((o - s) ** 2)
    r = np.sqrt(r2)

    def budget(u):
        v = (u * c.cal) ** 2
        return np.sqrt(v.mean((1, 2)) + 2.24 * v.std((1, 2), ddof=1) / np.sqrt(36 * 8))

    a, b = map(budget, errors(36))
    return locals()


def trial(c, rng, n, delta, ref=None):
    v = generate(c, rng, n, delta)
    x, y, r, a, b, truth = [v[k] for k in ["x", "y", "r", "a", "b", "truth"]]
    z = (x + y) / 2
    if ref is None:
        return np.column_stack([abs(x), abs(z)])
    out = []
    full = v["count"] / (v["nt"] * 8)
    start = time.perf_counter()

    def add(method, l, u, bad=False):
        nonlocal start
        bad = np.broadcast_to(bad, x.shape) | (l > u + 1e-10)
        sign = np.where(bad, 0, (l > 0).astype(int) - (u < 0).astype(int))
        out.append(
            pd.DataFrame(
                dict(
                    method=method,
                    coverage=(~bad) & (l <= delta) & (delta <= u),
                    realized=(~bad) & (l <= truth) & (truth <= u),
                    wrong=(sign != 0) & (sign != np.sign(delta)),
                    correct=(sign != 0) & (sign == np.sign(delta)),
                    abstain=(sign == 0) & ~bad,
                    incompatible=bad,
                    width=np.where(bad, np.nan, np.maximum(0, u - l)),
                    compute_us=(time.perf_counter() - start) * 1e6 / n,
                )
            )
        )
        start = time.perf_counter()

    add("point", x, x)
    for key, rad in [
        ("paired", 1.96 * v["se"]),
        ("quarter", 1.96 * v["block"]),
        ("year", t.ppf(0.975, c.years - 1) * v["year"]),
        ("null_O", ref[0]),
        ("null_blend", ref[1]),
    ]:
        add(
            key,
            x - rad if key != "null_blend" else z - rad,
            x + rad if key != "null_blend" else z + rad,
        )
    # Two-model MCS, a centered nonoverlapping quarter-block multiplier EPA test
    q = v["rx"].reshape(n, -1, 3).sum(2)
    crit = np.quantile(
        abs(q @ rng.choice([-1.0, 1.0], (q.shape[1], 199))),
        0.95,
        axis=1,
        method="higher",
    )
    add("MCS2", x - crit, x + crit)
    rad = 1.96 * np.sqrt(((v["rx"] ** 2 + v["ry"] ** 2) / 4).sum(1))
    add("independent", z - rad, z + rad)
    add("CS", x - a, x + a)
    add("project", np.maximum(x - a, y - b), np.minimum(x + a, y + b))
    add("equal", *lens(x, y, r, np.maximum(a, b), np.maximum(a, b)))
    l, u, bad = lens(x, y, r, a, b)
    add("unequal", l, u, bad)
    if c.noise == "bounded":
        # B,A determine midpoint and L is the known seasonal simulation baseline
        miss = (1 - full) * v["amp"]
        add(
            "box",
            full * l + (1 - full) * delta - miss,
            full * u + (1 - full) * delta + miss,
            bad,
        )
    k = t.ppf(1 - 0.025 / 6, c.years - 1)
    rl = np.maximum(0, r * r - k * v["yr"])
    s = np.linspace(0, 1, 41)[:, None]
    var = s * a * a + (1 - s) * b * b - s * (1 - s) * rl
    rad = np.sqrt(np.maximum(var, 0)) + k * (s * v["year"] + (1 - s) * v["year2"])
    center = s * x + (1 - s) * y
    add("joint", (center - rad).max(0), (center + rad).min(0), var.min(0) < 0)
    rev = x * y < 0
    pred = norm.cdf(x / np.maximum(v["se"], 1e-10)) * norm.cdf(
        -y / np.maximum(np.linalg.norm(v["ry"], axis=1), 1e-10)
    ) + norm.cdf(-x / np.maximum(v["se"], 1e-10)) * norm.cdf(
        y / np.maximum(np.linalg.norm(v["ry"], axis=1), 1e-10)
    )
    return pd.concat(out), np.column_stack(
        [
            rev,
            pred,
            full,
            truth,
            x,
            y,
            (x * truth < 0),
            ((v["o"] ** 2 * v["ok"]).sum((1, 2)) / v["count"] <= a * a)
            & ((v["s"] ** 2 * v["ok"]).sum((1, 2)) / v["count"] <= b * b),
        ]
    )


def main(smoke=False):
    allrows = []
    extras = []
    for j, row in enumerate(cfg["scenarios"]):
        c = SimpleNamespace(**dict(zip(cfg["columns"], row, strict=True)))
        rng = np.random.default_rng(cfg["seed"] + j)
        n = cfg["batch"]
        m = 100 if smoke else 2000
        N = 100 if smoke else c.reps
        cache = Path(os.environ["W"]) / ("sim_" + c.id + ".csv")
        if cache.exists() and not smoke and "--resume" in sys.argv:
            allrows.extend(pd.read_csv(cache).to_dict("records"))
            extras.append(json.load(open(cache.with_suffix(".json"))))
            continue
        tm = time.perf_counter()
        ref = np.sort(np.vstack([trial(c, rng, n, 0) for _ in range(m // n)]), axis=0)[
            int(np.ceil(0.95 * (m + 1))) - 1
        ]
        runs, ext = zip(*(trial(c, rng, n, c.delta, ref) for _ in range(N // n)))
        tab = pd.concat(runs)
        rows = []
        for key, g in tab.groupby("method"):
            rr = dict(
                id=c.id,
                delta=c.delta,
                method=key,
                n=N,
                width=g.width.mean(),
                compute_us=g.compute_us.mean(),
            )
            assert len(g) == N
            for metric in [
                "coverage",
                "realized",
                "wrong",
                "correct",
                "abstain",
                "incompatible",
            ]:
                p = g[metric].mean()
                rr[metric] = p
                for suffix, val in zip(["mcse", "low", "high"], ci(p, N)):
                    rr[metric + "_" + suffix] = val
            rows.append(rr)
        extra = dict(
            id=c.id,
            seconds=time.perf_counter() - tm,
            cut_O=ref[0],
            cut_blend=ref[1],
            **dict(
                zip(
                    "observed_reverse predicted_reverse fraction realized_D O_D A_D latent_sign_disagreement joint_budget_hit".split(),
                    np.vstack(ext).mean(0),
                )
            ),
        )
        print(c.id, N, round(extra["seconds"], 2), flush=True)
        if not smoke:
            pd.DataFrame(rows).to_csv(cache, index=False)
            json.dump(extra, open(cache.with_suffix(".json"), "w"))
        allrows.extend(rows)
        extras.append(extra)
    if not smoke:
        pd.DataFrame(allrows).to_csv("MONTE_CARLO_RESULTS.csv", index=False)
        pd.DataFrame(extras).to_csv("logs/simulation.csv", index=False)


if __name__ == "__main__":
    main("--smoke" in sys.argv)
