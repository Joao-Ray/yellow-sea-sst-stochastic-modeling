"""Monte Carlo tests under a fixed daily full-field estimand."""

from common import *
from scipy.signal import lfilter
from scipy.stats import norm, t
from src.statistics.bootstrap_inference import draws
from itertools import product
from statsmodels.stats.proportion import proportion_confint

N = 730
K = 720
B = 299
rng = np.random.default_rng(72047)
config = [
    ("mild", 0.4, 0.35, 40, 0, False),
    ("persistent", 0.97, 0.75, 180, 0, False),
    ("common_bias", 0.97, 0.75, 180, 0.15, False),
    ("mnar", 0.97, 0.75, 180, 0.15, True),
]
ix = {
    method: draws(N, 60, B, 311 + idx, method)
    for idx, method in enumerate(["moving", "stationary", "circular"])
}
space_index = np.concatenate(
    [rng.integers(0, 3, (B, 3))[:, :, None] * 2 + np.arange(2)], axis=-1
).reshape(B, 6)
weights = {}
for method, z in ix.items():
    weights[method] = np.array([np.bincount(i, minlength=N) for i in z], float)


def generator(k, ar, corr, scale, bias, mnar):
    x = np.arange(6) * 40
    L = np.linalg.cholesky(np.exp(-abs(x[:, None] - x) / scale))

    def error():
        v = rng.normal(size=(k, N + 365, 6)) @ L.T
        return lfilter([np.sqrt(1 - ar**2)], [1, -ar], v, axis=1)[:, 365:]

    shared = error()
    first = np.sqrt(corr) * shared + np.sqrt(1 - corr) * error()
    second = np.sqrt(corr) * shared + np.sqrt(1 - corr) * error()
    shocks = rng.normal(size=(k, N + 29, 6)) @ L.T
    h = lfilter(np.ones(30) / np.sqrt(30), [1.0], shocks, axis=1)[:, 29:]
    obs = np.ones(h.shape, dtype=bool)
    if mnar:
        obs = rng.random(h.shape) < 1 / (1 + np.exp(-(0.3 - 0.8 * h - 0.4 * first)))
        obs[:, :, :2] = False
    Y = np.where(obs, h + 0.5 * (first + second) + bias, np.nan)
    daily = regional(Y, np.ones(6))
    return daily, Y


def ratio_hac(x, band):
    m = np.nanmean(x, 1)
    zz = np.nan_to_num(x - m[:, None]) / np.isfinite(x).sum(1)[:, None]
    v = (zz**2).sum(1)
    for k in range(1, band + 1):
        v += 2 * (1 - k / (band + 1)) * (zz[:, k:] * zz[:, :-k]).sum(1)
    return m, np.sqrt(np.maximum(v, 1e-15))


def report(label, truth, method, lo, hi):
    decision = np.sign(lo) * (lo * hi > 0)
    correct = (decision != 0) & (decision == np.sign(truth))
    wrong = (decision != 0) & (decision != np.sign(truth))
    ci = proportion_confint(wrong.sum(), len(lo), method="wilson")
    return dict(
        scenario=label,
        D=truth,
        method=method,
        replicates=len(lo),
        coverage=np.mean((lo <= truth) & (hi >= truth)),
        correct=correct.mean(),
        wrong=wrong.mean(),
        wrong_lo=ci[0],
        wrong_hi=ci[1],
        no_decision=np.mean(decision == 0),
        width=np.mean(hi - lo),
        utility=np.mean(correct - 4 * wrong),
    )


results = []
mcs_rows = []
for label, ar, corr, scale, bias, mnar in config:
    ref, _ = generator(900, ar, corr, scale, 0, False)
    m, se = ratio_hac(ref, round(0.2 * N))
    cb = np.quantile(abs(m / se), 0.95)
    x, field = generator(K, ar, corr, scale, bias, mnar)
    m, se = ratio_hac(x, 59)
    _, fixed = ratio_hac(x, round(0.2 * N))
    complete = np.isfinite(x)
    centered = np.nan_to_num(x - m[:, None])
    intervals = {
        "HAC": (m - 1.96 * se, m + 1.96 * se),
        "fixed_b_reference": (m - cb * fixed, m + cb * fixed),
    }
    simulated_bound = 1.96 * np.std(np.nanmean(ref, 1), ddof=1)
    # Oracle design bias envelope with unobserved conditional shift intentionally omitted.
    intervals["reference_plus_bias"] = (
        m - simulated_bound - abs(bias),
        m + simulated_bound + abs(bias),
    )
    for method, a in weights.items():
        num = centered @ a.T
        den = complete.astype(float) @ a.T
        low, high = np.quantile(num / den, [0.025, 0.975], axis=1)
        intervals[method] = (m - high, m - low)
    # Time and contiguous spatial blocks are redrawn jointly. Maintain calendar support.
    nums = np.nan_to_num(field)
    den = np.isfinite(field)
    spatial_reps = []
    for j, cells in enumerate(space_index):
        values = nums[:, :, cells].sum(2)
        count = den[:, :, cells].sum(2)
        denominator = count @ weights["circular"][j]
        spatial_reps.append(
            np.divide(
                values @ weights["circular"][j],
                denominator,
                out=np.full(K, np.nan),
                where=denominator > 0,
            )
        )
    q = np.array(spatial_reps).T
    finite = np.isfinite(q)
    spatial_lo, spatial_hi = np.nanquantile(
        q - np.nanmean(q, axis=1)[:, None], [0.025, 0.975], axis=1
    )
    intervals["time_space_blocks"] = (m - spatial_hi, m - spatial_lo)
    # Complete three-candidate fixed family. True contrasts D, 2D+.12, D+.12.
    # Add separate area contrast from the rightmost cells so statistics differ.
    right = regional(field, np.arange(6) >= 3)
    right = np.where(np.isfinite(right), right, x)
    mr = np.nanmean(right, 1)
    ql = (
        np.nan_to_num(right - mr[:, None])
        @ weights["stationary"].T
        / (complete.astype(float) @ weights["stationary"].T)
    )
    q0 = (
        centered
        @ weights["stationary"].T
        / (complete.astype(float) @ weights["stationary"].T)
    )
    sampling = np.stack([q0, 1.5 * q0 + 0.5 * ql, 0.5 * q0 + 0.5 * ql], axis=1)
    sd = sampling.std(2, ddof=1)
    crit = np.quantile(
        np.max(abs(sampling) / np.maximum(sd[:, :, None], 1e-12), axis=1), 0.95, axis=1
    )
    intervals["simultaneous_max_t"] = (m - crit * sd[:, 0], m + crit * sd[:, 0])
    for effect in [-0.10, 0, 0.10, 0.30]:
        for method, (lo, hi) in intervals.items():
            results.append(report(label, effect, method, lo + effect, hi + effect))
        loss = np.array([0.0, effect, 2 * effect + 0.12])
        true_best = np.flatnonzero(loss == loss.min())
        margins = np.vstack(
            [
                m + effect,
                1.5 * m + 0.5 * mr + 2 * effect + 0.12,
                0.5 * m + 0.5 * mr + effect + 0.12,
            ]
        ).T
        # MCS range test with pairwise standardized differences, then eliminate
        # model with largest standardized loss relative to any remaining competitor.
        declared = []
        retained = []
        pairs = [(0, 1), (0, 2), (1, 2)]
        for j in range(K):
            members = set(range(3))
            while len(members) > 1:
                keep = [
                    h for h, (a, b) in enumerate(pairs) if a in members and b in members
                ]
                vals = margins[j, keep] / sd[j, keep]
                critical = np.quantile(
                    np.max(abs(sampling[j, keep]) / sd[j, keep, None], axis=0), 0.95
                )
                worst = int(np.argmax(abs(vals)))
                if abs(vals[worst]) <= critical:
                    break
                a, b = pairs[keep[worst]]
                members.remove(b if vals[worst] > 0 else a)
            retained.append(set(true_best) <= members)
            declared.append(
                (len(members) == 1, members.issubset(true_best) and len(true_best) == 1)
            )
        a = np.array(declared)
        mcs_rows.append(
            dict(
                scenario=label,
                D=effect,
                coverage=np.mean(retained),
                correct=np.mean(a[:, 0] & a[:, 1]),
                wrong=np.mean(a[:, 0] & ~a[:, 1]),
                no_decision=np.mean(~a[:, 0]),
                paths=K,
            )
        )
    print(
        label,
        "fixed-b calibrated critical",
        cb,
        "undefined space resamples",
        int((~finite).sum()),
        flush=True,
    )
save(results, "inference")
save(mcs_rows, "mcs")
# Approximate power on the primary archive density, with sigma varied as a planning sensitivity.
planning = []
for days, sd in product([365, 1095, 3652, 22354], [4.56, 5.337, 7.0]):
    se = sd / np.sqrt(days)
    for d in [0.1, 0.3]:
        planning.append(
            dict(
                days=days,
                calendar_sd=sd,
                D=d,
                mde80=(norm.ppf(0.975) + norm.ppf(0.8)) * se,
                power=norm.cdf(-1.96 - d / se) + norm.sf(1.96 - d / se),
            )
        )
save(planning, "power")
