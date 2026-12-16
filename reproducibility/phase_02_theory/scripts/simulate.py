"""Independent numerical checks, including constrained optimization and known-law sampling."""

from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
from scipy.stats import norm
from src.statistics.loss_decomposition import contrast
from src.statistics.partial_identification import lens, tie_radius
from src.statistics.ranking_reversal import reversal
from src.statistics.ranking_bounds import cantelli
from src.statistics.multi_model_ranking import ranks, flips
from src.statistics.ranking_stability import sensitivity
from src.statistics.covariance_models import space_time
from src.statistics.bootstrap_inference import draws, means, hac

B = Path(__file__).resolve().parents[1]
seed = 260217
rng = np.random.default_rng(seed)
out = []


def save(name, params, reference, value, n=1, meaning="identity", tol=None):
    err = abs(reference - value)
    if tol is None:
        tol = 1e-9
    out.append(
        dict(
            case=name,
            seed=seed,
            sequence=len(out) + 1,
            params=params,
            n=n,
            reference=reference,
            computed=value,
            error=err,
            tolerance=tol,
            kind=meaning,
            result=(
                ("PASS" if err <= tol else "FAIL")
                if meaning != "diagnostic"
                else "DESCRIPTIVE"
            ),
        )
    )


def mc(name, params, p, values):
    save(
        name,
        params,
        p,
        values.mean(),
        len(values),
        "Monte Carlo",
        max(1e-4, 5 * np.sqrt(p * (1 - p) / len(values))),
    )


a, b, y = rng.normal(size=(3, 100))
g = b - a
v = rng.normal(size=100)
w = np.ones(100)
for k, j, z in [
    ("same_product", b, y),
    ("same_forecast", a, v),
    ("orthogonal", b, y + v - g * (g @ v) / (g @ g)),
]:
    d, e, s, cap = contrast(a, j, y, z, w)
    save(k, "100 equal cells", 0.0, e - d)
    save(k + "_bound_violation", "100 equal cells", 0.0, max(0, abs(s) - cap))
d, e, s, cap = contrast(a, b, y, v, w)
d1, e1, s1, _ = contrast(1.8 * a + 32, 1.8 * b + 32, 1.8 * y + 32, 1.8 * v + 32, w)
save("units", "C to F", sensitivity(d, s), sensitivity(d1, s1))
save("tiny_margin", "D=1e-200 shift=-2e-200", 2 / 3, sensitivity(1e-200, -2e-200))
N = 120000
for rho in [-0.85, 0, 0.85]:
    S = np.array([[1, rho], [rho, 1]])
    X = rng.multivariate_normal([0, 0], S, N)
    for shift in [-0.9, 0, 1.2]:
        mu = [0.5, 0.5 + shift]
        mc("Gaussian", str((rho, mu)), reversal(mu, S), np.prod(X + mu, 1) < 0)
    V = X / np.sqrt(rng.chisquare(3, (N, 1)) / 3)
    mc("Student", str((rho, 3)), reversal([1.6, 1.6], S, 3), np.prod(V + 1.6, 1) < 0)
for k, Z in [
    ("t3", rng.standard_t(3, (N, 2))),
    ("skew", rng.exponential(size=(N, 2)) - 1),
    ("mixture", rng.normal(size=(N, 2)) * rng.choice([0.2, 6], (N, 1), p=[0.95, 0.05])),
    ("spikes", rng.choice([0, -20, 20], (N, 2), p=[0.98, 0.01, 0.01])),
]:
    U = Z / Z.std(0) + 1.3
    save(
        "normal_misspecification",
        k + " standardized +1.3",
        reversal([1.3, 1.3], np.eye(2)),
        (U.prod(1) < 0).mean(),
        N,
        "diagnostic",
    )
    save(
        "Cantelli_excess",
        k,
        0,
        max(0, (U[:, 0] <= 0).mean() - cantelli(U[:, 0].mean(), U[:, 0].var())),
        N,
    )
# Parametric spatiotemporal experiment: separable covariance, spatial scales and varying SD.
for phi in [0, 0.6, 0.95]:
    for length in [0.3, 5.0]:
        n = 80
        distance = cdist(np.arange(8)[:, None], np.arange(8)[:, None])
        K = space_time(distance, 0, [(1, length, phi, "exp")])
        q = np.linspace(0.5, 1.5, 8) / 8
        time = phi ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
        true = np.sqrt((q @ K @ q) * time.mean())
        paths = (
            rng.normal(size=(1200, n)) @ np.linalg.cholesky(time).T * np.sqrt(q @ K @ q)
        )
        mu = 0.1
        params = f"phi={phi} L={length} 8 sites x80 mean=.1"
        mc("correlated_sign", params, norm.cdf(-mu / true), paths.mean(1) < -mu)
        save(
            "iid_approx",
            params,
            norm.cdf(-mu * np.sqrt(n / (q @ K @ q))),
            (paths.mean(1) < -mu).mean(),
            len(paths),
            "diagnostic",
        )
        se = np.array([hac(p, 9) for p in paths])
        save(
            "HAC_coverage",
            params,
            0.95,
            (abs(paths.mean(1)) <= 1.96 * se).mean(),
            len(paths),
            "diagnostic",
        )
        idx = draws(n, 10, 499, seed)
        boot = means(paths.T, idx)
        l, h = np.quantile(boot, [0.025, 0.975], axis=0)
        save(
            "CBB_coverage_common_draws",
            params,
            0.95,
            ((l <= 0) & (h >= 0)).mean(),
            len(paths),
            "diagnostic",
        )
# Independent optimization, radii unequal, positive intersection.
errors = []
for i in range(80):
    p, q, t = rng.normal(size=(3, 4))
    r0, r1 = np.linalg.norm(p) * rng.uniform(1.01, 2), np.linalg.norm(q) * rng.uniform(
        1.01, 2
    )
    d0, d1 = 0.5 + p @ t, 0.5 + q @ t
    G, R = np.linalg.norm(t) / 2, np.linalg.norm(q - p)
    lo, hi = lens(d0, d1, G, R, r0, r1)
    constraints = [
        dict(
            type="ineq",
            fun=lambda x, y=y, r=r: r - np.linalg.norm(x - y),
            jac=lambda x, y=y: -(x - y) / max(np.linalg.norm(x - y), 1e-30),
        )
        for y, r in [(p, r0), (q, r1)]
    ]
    for sign, end in [(1, lo), (-1, hi)]:
        fit = minimize(
            lambda x: sign * (0.5 + x @ t),
            np.zeros(4),
            jac=lambda x: sign * t,
            method="SLSQP",
            constraints=constraints,
            options=dict(ftol=1e-9, maxiter=500),
        )
        assert fit.success, fit.message
        errors.append(abs(sign * fit.fun - end))
    r = tie_radius(d0, d1, G, R)
    u, v = lens(d0, d1, G, R, r, r)
    errors.append(min(abs(u), abs(v)))
save(
    "two_ball_extrema_and_tie",
    "80 random R4 cases, SLSQP",
    0,
    max(errors),
    len(errors),
    tol=1e-6,
)
models = rng.normal(size=(7, 12))
T = rng.normal(size=(10000, 12))
loss = ((models[None, :, :] - T[:, None, :]) ** 2).mean(2)
mass, rank, H = ranks(loss)
save("rank_rows", "7 forecasts, 12 cells", 0, max(abs(mass.sum(1) - 1)), len(T))
save("rank_columns", "7 forecasts, 12 cells", 0, max(abs(mass.sum(0) - 1)), len(T))
save("best3", "7 forecasts, 12 cells", 3, mass[:, :3].sum(), len(T))
F = flips(loss, loss[::-1])
save("symmetry", "7 forecasts", 0, abs(F - F.T).max(), len(T))
r = pd.DataFrame(out)
r.to_csv(B / "SIMULATION_VALIDATION.csv", index=False)
print(r.groupby(["case", "result"]).size())
print("seed", seed, "SLSQP max error", max(errors))
assert not (r.result == "FAIL").any()
