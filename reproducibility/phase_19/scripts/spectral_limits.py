"""Fixed design illustrations for the Gaussian limits. No empirical inputs."""
from fractions import Fraction as F
from pathlib import Path
import csv
import numpy as np
from scipy.stats import chi2

OUT = Path(__file__).resolve().parents[1] / "results"


def solve(matrix, vec):
    # Positive pivots of a strictly positive definite rational matrix.
    a = [list(map(F, row)) + [F(v)] for row, v in zip(matrix, vec)]
    for i in range(len(a)):
        pivot = a[i][i]
        assert pivot > 0
        a[i] = [x / pivot for x in a[i]]
        for j in range(len(a)):
            if j != i:
                a[j] = [x - a[j][i] * y for x, y in zip(a[j], a[i])]
    return [row[-1] for row in a]


def rows():
    # Exact AR completion checks, common white prefix.
    for n in (2, 3, 8, 16, 32):
        block = [[int(i == j) for i in range(n)] for j in range(n)]
        upper = 1 / sum(solve(block, [1] * n))
        assert upper == F(1, n)
        for ratio in (F(1, 2), F(99, 100)):
            atom = ratio * upper
            c = [F(i == 0) - atom for i in range(n)]
            coeff = solve([[c[abs(i-j)] for i in range(n-1)] for j in range(n-1)], c[1:])
            innovation = c[0] - sum(b*t for b,t in zip(coeff, c[1:]))
            assert innovation > 0
            # Check every entry of the companion state Lyapunov equation.
            for j in range(n - 1):
                assert sum(b*c[abs(j-i)] for i,b in enumerate(coeff)) == c[j+1]
            assert all(c[k] + atom == int(k == 0) for k in range(n))
            next_lag = atom + sum(b*t for b,t in zip(coeff, reversed(c[1:])))
            yield n, upper, atom, coeff[0], innovation, next_lag


def persistence():
    # T/tau controls the total span in units of correlation time.
    for n in (2, 8, 32, 128):
        t = np.linspace(0, 1, n)
        k0 = np.eye(n) + np.ones((n,n))
        for span in (0.001, 0.01, 0.1, 1., 10.):
            k1 = np.eye(n) + np.exp(-span * np.abs(t[:,None] - t))
            def ld(x):
                return np.linalg.slogdet(x)[1]
            log_a = (ld(k0)+ld(k1))/4 - ld((k0+k1)/2)/2
            assert log_a < 0
            kl = (np.linalg.solve(k1,k0).trace()-n+ld(k1)-ld(k0))/2
            required = int(np.ceil(np.log(0.19)/(2*log_a)))
            yield n, span, *[f"{x:.10g}" for x in (kl, log_a, np.sqrt(-np.expm1(2*log_a)))], required


def deployments():
    for r in (1.1, 1.25, 1.5, 2., 3., 5.):
        d = np.arange(1, 10000)
        p = chi2.sf(chi2.isf(0.05, d)/r,d)
        i = np.flatnonzero(p >= 0.95)[0]
        assert i > 0 and p[i-1] < 0.95
        yield r, d[i], f"{p[i-1]:.10g}", f"{p[i]:.10g}"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, head, table in [
        ("extension","n,atom_sup,atom,common_ar_coefficient,innovation_variance,cov_at_lag_n",rows),
        ("span","n,T_over_tau,KL_per_deployment,log_affinity,TV_upper_one,necessary_deployments_05",persistence),
        ("contrast","variance_ratio,min_deployments,power_previous,power",deployments)
    ]:
        with (OUT/f"spectral_{name}.csv").open("w", newline="") as f:
            writer = csv.writer(f,lineterminator="\n")
            writer.writerow(head.split(","))
            writer.writerows(table())
