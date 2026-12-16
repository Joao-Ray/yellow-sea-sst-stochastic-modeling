"""Known-truth experiments. Every output row represents generated data or exact design moments."""

import itertools
import numpy as np
from scipy.linalg import solve, cho_factor, cho_solve
from scipy.stats import norm, multivariate_normal
from common import save
from src.statistics.bootstrap_inference import draws
from src.statistics.partial_identification import lens

SEED = 60918
rng = np.random.default_rng(SEED)


def expcov(x, scale):
    return np.exp(-abs(x[:, None] - x) / scale)


def summ(d, lo, hi):
    sign = np.where(lo > 0, 1, np.where(hi < 0, -1, 0))
    yes = sign != 0
    return dict(
        coverage=np.mean((lo <= d) & (d <= hi)),
        wrong=np.mean(yes & (sign != np.sign(d))),
        correct=np.mean(yes & (sign == np.sign(d))),
        undecided=np.mean(~yes),
        width=np.mean(hi - lo),
    )


budget_rows = []


def latent():
    # 8 time points × 6 spatial observations, observable contrasts at common support.
    n = 48
    k = 1200
    x = np.arange(6) * 40.0
    t = np.arange(8)
    spatial = expcov(x, 90)
    temporal = 0.82 ** abs(t[:, None] - t)
    covariance = np.kron(temporal, spatial)
    phi = np.tile(np.linspace(-0.4, 0.4, 6), 8)
    design = np.column_stack([np.ones(n), phi])
    contrast = np.tile(np.linspace(0.8, 1.2, 6), 8) / n
    select = np.arange(n) % 4 == 0
    identity = np.eye(n)
    for name, rho, shift in [
        ("independent", 0.0, 0.0),
        ("shared", 0.75, 0.0),
        ("shifted", 0.75, 0.7),
    ]:
        # Products share a stochastic error and may share a nonzero deterministic discrepancy.
        truth = rng.multivariate_normal(np.zeros(n), covariance, k)
        shared = rng.multivariate_normal(np.zeros(n), 0.35 * covariance, k)
        innovation = rng.standard_normal((2, k, n)) * 0.55
        bias = np.array([[0.2, 0.45], [-0.2, -0.3]])
        y = (
            truth[None, :, :]
            + (bias @ design.T)[:, None, :]
            + np.sqrt(rho) * shared[None, :, :]
            + innovation
            + shift
        )
        ref = truth[:, select] + rng.normal(0, 0.1, (k, select.sum()))
        data = np.concatenate([y[0], y[1], ref], axis=1)
        target = truth @ contrast
        dp = 0.18 - target
        H0 = np.vstack([identity, identity])
        for method in [
            "proxy_mean",
            "triple_cov",
            "iid_bayes",
            "separable_gp",
            "state_space",
            "correlated_gp",
            "correlated_anchor",
        ]:
            if method in ("proxy_mean", "triple_cov"):
                value = y.mean(0)
                if method == "triple_cov":
                    xy = y[:, :, select]
                    # method-of-moments under covariance orthogonality; check against known generator
                    a, b = xy
                    da, db, dr = (
                        a - a.mean(1)[:, None],
                        b - b.mean(1)[:, None],
                        ref - ref.mean(1)[:, None],
                    )

                    def cross(x, z):
                        return (x * z).mean(1)

                    noise0 = np.maximum(
                        0.005,
                        cross(da, da)
                        - cross(da, db)
                        * cross(da, dr)
                        / np.maximum(0.05, cross(db, dr)),
                    )
                    noise1 = np.maximum(
                        0.005,
                        cross(db, db)
                        - cross(da, db)
                        * cross(db, dr)
                        / np.maximum(0.05, cross(da, dr)),
                    )
                    weight = noise1 / (noise0 + noise1)
                    value = weight[:, None] * y[0] + (1 - weight[:, None]) * y[1]
                    se = np.sqrt(noise0 * noise1 / (noise0 + noise1) / n)
                else:
                    se = np.ones(k) * 0.55 / np.sqrt(2 * n)
                estimate = value @ contrast
                b_est = np.zeros((2, k, n))
            else:
                use_anchor = method == "correlated_anchor"
                K = {
                    "iid_bayes": identity,
                    "state_space": np.kron(temporal, np.eye(6)),
                }.get(method, covariance)
                if use_anchor:
                    H = np.vstack([H0, identity[select]])
                else:
                    H = H0
                m = len(H)
                V = np.eye(m) * 0.55**2
                if use_anchor:
                    V[2 * n :, 2 * n :] = np.eye(select.sum()) * 0.01
                if method.startswith("correlated"):
                    V[: 2 * n, : 2 * n] += 0.35 * rho * np.tile(covariance, (2, 2))
                B = np.zeros((m, 4))
                B[:n, :2] = design
                B[n : 2 * n, 2:] = design
                # independent N(0,.6²) bias-coefficient priors, proper prior fixes level in proxy-only models.
                P = 0.6**2 * np.eye(4)
                var = H @ K @ H.T + V + B @ P @ B.T
                fac = cho_factor(var)
                a = K @ contrast
                l = cho_solve(fac, H @ a)
                estimate = data[:, :m] @ l
                se = np.sqrt(max(0, contrast @ a - l @ (H @ a)))
                coef = (data[:, :m] @ cho_solve(fac, B @ P)).reshape(k, 2, 2)
                b_est = np.einsum("kji,ni->jkn", coef, design)
            predict = 0.18 - estimate
            bias_true = (bias @ design.T)[:, None, :] + shift
            metrics = summ(dp, predict - 1.96 * se, predict + 1.96 * se)
            yield dict(
                scenario=name,
                method=method,
                replicates=k,
                rmse=np.sqrt(np.mean((estimate - target) ** 2)),
                bias_rmse=np.sqrt(np.mean((b_est - bias_true) ** 2)),
                **metrics
            )
        # Independent score budget: calibration on a generated independent period,
        # use orthogonal-array laws with known differences. No widening after scoring.
        actual = np.sqrt(np.mean((y - truth[None]) ** 2, axis=-1))
        for portion, label in [
            (slice(400, 800), "same_law"),
            (slice(800, None), "conditional_shift"),
        ]:
            rv = np.quantile(actual[:, :400], 0.975, axis=1)
            eval_y = y[:, portion].copy()
            if label == "conditional_shift":
                eval_y[1] += 0.9
            eval_truth = truth[portion]
            eligible = np.all(
                np.sqrt(np.mean((eval_y - eval_truth[None]) ** 2, -1)) <= rv[:, None],
                axis=0,
            )
            compatible = np.sqrt(np.mean((eval_y[0] - eval_y[1]) ** 2, 1)) <= rv.sum()
            budget_rows.append(
                dict(
                    scenario=name,
                    evaluation=label,
                    paths=eligible.size,
                    r0=rv[0],
                    r1=rv[1],
                    compliance=eligible.mean(),
                    compatibility=compatible.mean(),
                )
            )


save(latent(), "latent_models")
save(budget_rows, "synthetic_budget")


def diagram():
    # Under this Gaussian design the proxy-mean standard error is exact conditional on support.
    n = 360
    time = np.arange(n)
    signal = np.arange(8) * 40.0
    for d, amplitude, coverage, corr, phi, length, state in itertools.product(
        [0.0, -0.10, 0.10, 0.30],
        [0.15, 0.5, 1.0],
        [0.25, 0.5, 1.0],
        [0.0, 0.75],
        [0.3, 0.95],
        [40.0, 180.0],
        ["mixed", "stratified"],
    ):
        m = int(coverage * 8)
        k = expcov(signal[:m], length)
        deff_t = (n + 2 * np.sum((n - time[1:]) * phi ** time[1:])) / n**2
        spatial = k.mean()
        beta = 0.0 if state == "mixed" else 0.3 * amplitude
        sigma = amplitude * np.sqrt((1 + corr) / 2 * deff_t * spatial)
        empirical = rng.normal(d + beta, sigma, 1000)
        pred_std = 1.96 * sigma
        # Omitted-cell directional range: hypothetical 0.40°C² differential per missing cell.
        margin = 0.4 * (1 - coverage)
        lower = empirical - pred_std - margin - abs(beta)
        upper = empirical + pred_std + margin + abs(beta)
        differential = 0.0 if state == "mixed" else 0.20 * amplitude
        d0 = d + beta + differential
        d1 = d + beta - differential
        # Same supports, known variance parameterization. P(product signs differ).
        a = rng.multivariate_normal(
            [d0, d1],
            amplitude**2 * deff_t * spatial * np.array([[1, corr], [corr, 1]]),
            1000,
        )
        # Numerical unit conversion assumes 2G=1 degC for this controlled diagram.
        ri = np.hypot(amplitude * np.sqrt(2 * (1 - corr)), 2 * differential)
        single = amplitude * np.sqrt(deff_t * spatial)
        limits = -np.array([d0, d1]) / single
        analytic_flip = norm.cdf(limits).sum() - 2 * multivariate_normal.cdf(
            limits, cov=[[1, corr], [corr, 1]], rng=rng
        )
        # Fixed no-widening hypothetical radius chosen for both products.
        ratio = 0.8 / ri
        yield dict(
            D=d,
            sigma=amplitude,
            coverage_fraction=coverage,
            rho=corr,
            ar=phi,
            length=length,
            state=state,
            common_bias=beta,
            differential_bias=differential,
            product_R=ri,
            radius_sum=0.8,
            feasible_ratio=ratio,
            effective_n=1 / (deff_t * spatial),
            signal_ratio=d / (abs(beta) + margin + pred_std),
            flip=np.mean(a[:, 0] * a[:, 1] < 0),
            analytic_flip=analytic_flip,
            regime=(
                "incompatible"
                if ratio < 1
                else "useful" if abs(d) > abs(beta) + margin + pred_std else "weak"
            ),
            **summ(d, lower, upper)
        )


save(diagram(), "phase_diagram")
