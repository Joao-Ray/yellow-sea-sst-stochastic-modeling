"""Daily 30-day-ahead simulation with persistent, shared observation errors."""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import lfilter, fftconvolve
from scipy.stats import norm, t

SEED = 51731
N = 1096
G = 6
BATCH = 40
# id, daily temperature phi, error phi, error correlation, bias, mask, law, effect
SCENARIOS = [
    ("weak_null", 0.85, 0.15, 0.25, 0, "full", "normal", 0),
    ("persistent_null", 0.98, 0.97, 0.75, 0, "full", "normal", 0),
    ("persistent_signal", 0.98, 0.97, 0.75, 0, "full", "normal", 0.10),
    ("shared_bias", 0.96, 0.90, 0.85, 0.22, "full", "normal", 0.10),
    ("sparse_mcar", 0.97, 0.90, 0.50, 0, "mcar", "normal", 0.10),
    ("mnar", 0.97, 0.94, 0.50, 0.12, "mnar", "normal", 0.10),
    ("structural_zero", 0.96, 0.85, -0.35, 0.10, "zero", "normal", -0.20),
    ("heavy_tail", 0.97, 0.93, 0.40, 0, "mnar", "t5", 0),
]
CORR = np.exp(-abs(np.arange(G)[:, None] - np.arange(G)) * 40 / 100)
CHOLESKY = np.linalg.cholesky(CORR)


def ar(rng, n, phi, days, law):
    innovations = rng.standard_normal((n, days, G))
    if law == "t5":
        innovations *= np.sqrt(3 / rng.chisquare(5, (n, days, 1)))
    innovations = innovations @ CHOLESKY.T
    innovations *= np.sqrt(1 - phi**2)
    return lfilter([1], [1, -phi], innovations, axis=1)


def sample(rng, spec, n, effect):
    _, phi, psi, rho, bias, mask, law, _ = spec
    spin = 600
    s = ar(rng, n, phi, N + spin + 30, law)
    truth_anomaly = s[:, spin + 30 :]
    forecast_anomaly = phi**30 * s[:, spin:-30]
    residual = truth_anomaly - forecast_anomaly
    x = ar(rng, n, psi, N + spin, law)[:, spin:] * 0.40
    y = ar(rng, n, psi, N + spin, law)[:, spin:] * 0.40
    e1 = bias + x
    e2 = 0.60 * bias + 1.4 * (rho * x + np.sqrt(1 - rho**2) * y)
    m1 = np.ones_like(residual, dtype=bool)
    m2 = m1.copy()
    if mask == "mcar":
        m1 = rng.random(residual.shape) < 0.55
        m2 = rng.random(residual.shape) < 0.65
    if mask == "mnar":
        m1 = rng.random(residual.shape) < 0.58 + 0.35 * np.tanh(truth_anomaly + e1)
        m2 = rng.random(residual.shape) < 0.65 - 0.25 * np.tanh(truth_anomaly - e2)
    if mask == "zero":
        m1[:, :, :3] = False
        m2[:, :, 2:5] = False
    # Predictions are forecast_anomaly + effect +/- 0.25, plus seasonal SST.
    # Expanding squares gives effect minus the forecast innovation minus proxy error.
    ds = [effect - residual - e for e in [e1, e2]]
    good = m1 & m2
    count = good.sum(axis=(1, 2))
    first = (ds[0] * good).sum((1, 2)) / count
    blend = ((ds[0] + ds[1]) * 0.5 * good).sum((1, 2)) / count
    score = ((ds[0] - first[:, None, None]) * good).sum(2) / count[:, None]
    return first, blend, score, (effect - residual).mean((1, 2)), count / (N * G)


def variance_bound(spec):
    _, phi, psi, _, _, _, _, _ = spec
    k = np.arange(1, N)
    # Overlapping 30-day forecast innovations have finite lag support.
    a = np.zeros(N)
    lag = np.arange(30)
    a[:30] = phi**lag * (1 - phi ** (2 * (30 - lag)))
    c = a + 0.16 * psi ** np.arange(N)
    return CORR.mean() * (N * c[0] + 2 * ((N - k) * c[1:]).sum()) / N**2


def summarize(key, name, center, radius, effect, realization):
    left, right = center - radius, center + radius
    declared = (left > 0).astype(int) - (right < 0).astype(int)
    result = dict(
        scenario=key,
        method=name,
        effect=effect,
        n=len(center),
        width=float(np.broadcast_to(2 * radius, center.shape).mean()),
    )
    z = norm.ppf(0.975)
    for label, event in {
        "coverage": (left <= effect) & (effect <= right),
        "realized_coverage": (left <= realization) & (realization <= right),
        "wrong": (declared != 0) & (declared != np.sign(effect)),
        "correct": (declared != 0) & (declared == np.sign(effect)),
        "abstain": declared == 0,
    }.items():
        n = len(event)
        p = event.mean()
        middle = (p + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        result.update(
            {
                label: p,
                label + "_lo": max(0, middle - half),
                label + "_hi": min(1, middle + half),
            }
        )
    return result


def run(reps=1600):
    rows = []
    diag = []
    for i, spec in enumerate(SCENARIOS):
        name, *_, effect = spec

        def spawn(s, delta):
            rng = np.random.default_rng(np.random.SeedSequence([SEED, i, s]))
            return [
                np.concatenate(k)
                for k in zip(
                    *(sample(rng, spec, BATCH, delta) for _ in range(reps // BATCH))
                )
            ]

        x, y, score, truth, observed = spawn(1, effect)
        nullx, nully, *_ = spawn(0, 0)
        k = int(np.ceil(0.95 * (reps + 1))) - 1
        refx, refy = [np.sort(abs(v))[k] for v in (nullx, nully)]
        ac = fftconvolve(score, score[:, ::-1], axes=1)[:, N - 1 : N + 60]
        blocks = score[:, :1092].reshape(reps, 12, 91).sum(2)
        adjusted = blocks - blocks.mean(1, keepdims=True)
        methods = {
            "Naive": (x, 1.96 * np.sqrt(ac[:, 0])),
            "HAC29": (
                x,
                1.96
                * np.sqrt(
                    np.maximum(
                        0, ac[:, 0] + 2 * ac[:, 1:30] @ (1 - np.arange(1, 30) / 30)
                    )
                ),
            ),
            "HAC59": (
                x,
                1.96
                * np.sqrt(
                    np.maximum(
                        0, ac[:, 0] + 2 * ac[:, 1:60] @ (1 - np.arange(1, 60) / 60)
                    )
                ),
            ),
            "Batch91": (x, t.ppf(0.975, 11) * np.sqrt(12 / 11 * (adjusted**2).sum(1))),
            "Null ref": (x, refx),
            "Null blend": (y, refy),
        }
        if spec[5] == "full":
            methods["Variance + bias"] = (
                x,
                np.sqrt(variance_bound(spec) / 0.05) + abs(spec[4]),
            )
        rows += [
            summarize(name, m, a, b, effect, truth) for m, (a, b) in methods.items()
        ]
        diag.append(
            dict(
                scenario=name,
                mean_support=observed.mean(),
                proxy_bias=x.mean() - effect,
                blend_bias=y.mean() - effect,
                latent_mean=truth.mean(),
            )
        )
        print(name, flush=True)
    if reps > 40:
        pd.DataFrame(rows).to_csv("results/daily.csv", index=False)
        pd.DataFrame(diag).to_csv("results/daily_support.csv", index=False)
        Path("results/daily_design.json").write_text(
            json.dumps(
                {
                    "seed": SEED,
                    "n_days": N,
                    "reps": reps,
                    "columns": [
                        "scenario",
                        "phi",
                        "psi",
                        "rho",
                        "bias",
                        "mask",
                        "law",
                        "effect",
                    ],
                    "scenarios": SCENARIOS,
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    run(40 if "--smoke" in sys.argv else 1600)
