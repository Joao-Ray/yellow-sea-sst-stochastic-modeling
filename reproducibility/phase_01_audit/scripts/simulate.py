from core import *
from scipy.special import ndtr
from scipy.signal import lfilter
from scipy.spatial.distance import cdist
import matplotlib.pyplot as plt

g = pd.read_csv(P / "submission/results/product_grid.csv").pivot(
    index=["lat", "lon"], columns="pass", values="n_days"
)
y, x = np.radians(np.array(g.index.tolist()).T)
pos = np.c_[np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)] * 6371
a = np.cos(y)
a /= a.sum()
dist = cdist(pos, pos)
r = np.random.default_rng(20261218)
rows = []
for scale in [10, 15, 20, 30, 50, 75, 100, 150, 200, 300, 600, 1200]:
    C = np.exp(-dist / scale)
    z = np.linalg.cholesky(C) @ r.normal(size=(len(a), 4000))
    for k in g:
        w = a * g[k].values
        w /= w.sum()
        sd = ((w - a) @ C @ (w - a)) ** 0.5
        for mu in [0.05, 0.1, 0.2]:
            rows.append([scale, k, mu, ndtr(-mu / sd), (((w - a) @ z + mu) < 0).mean()])
one = pd.DataFrame(rows, columns=["km", "pass", "mu", "analytic", "mc"])
one.to_csv(L / "ED1.csv", index=False)
r = np.random.default_rng(20261215)
rows = []
for phi in [0, 0.85]:
    coeff = []
    for alpha in [0.1, 0.7]:

        def draw():
            z = r.normal(size=(4000, 1096))
            z[:, 1:] *= (1 - phi**2) ** 0.5
            return lfilter([1], [1, -phi], z, axis=1)

        c, z, u = draw(), draw(), draw()
        coeff.append(
            np.array(
                [
                    (c * z + 0.25 * (1 - 2 * alpha) * z * z).mean(1),
                    -0.5 * (z * z).mean(1),
                    -0.5 * (u * z).mean(1),
                ]
            )
        )
    for w in [0.15, 0.35, 0.5, 0.65, 0.85]:
        truth, b, e = w * coeff[0] + (1 - w) * coeff[1]
        for rho in np.arange(-12, 13) / 20:
            m = truth + rho * b + (1 - rho**2) ** 0.5 * e
            rows.append(
                [
                    phi,
                    w,
                    rho,
                    0.3 * w - 0.1 - 0.5 * rho,
                    m.mean(),
                    (m < 0).mean(),
                    (m * truth < 0).mean(),
                    *np.quantile(m, [0.025, 0.975]),
                ]
            )
two = pd.DataFrame(
    rows,
    columns=["phi", "w", "rho", "expected", "mean", "negative", "flip", "lo", "hi"],
)
two.to_csv(L / "ED2.csv", index=False)
r = np.random.default_rng(20261216)
rows = []
summer = pd.date_range("2022-01-01", "2025-12-31").month.isin([6, 7, 8])
for k in [1, 30]:
    z = r.normal(size=(4000, len(summer) + k - 1))
    z = lfilter(np.ones(k) / np.sqrt(k), [1], z)[:, k - 1 :]
    for sigma in [1, 2]:
        for shift0 in [0, 1]:
            for rule in ["fixed", "scale", "both"]:
                scale = np.where(summer, sigma, 1)
                error = (z * scale + summer * shift0 * (rule != "both")) / (
                    scale if rule != "fixed" else 1
                )
                radius = np.partition(abs(error[:, :365]), 347, axis=1)[:, 347, None]
                hit = abs(error[:, 365:]) <= radius
                h = hit[:, summer[365:]].mean(1)
                rows.append(
                    [
                        k,
                        sigma,
                        shift0,
                        rule,
                        hit.mean(),
                        h.mean(),
                        h.std() / np.sqrt(len(h)),
                        np.argmin(abs(h - np.median(h))) + 1,
                    ]
                )
three = pd.DataFrame(
    rows,
    columns=[
        "k",
        "sigma",
        "shift",
        "rule",
        "overall",
        "summer",
        "se",
        "median_example",
    ],
)
three.to_csv(L / "ED3.csv", index=False)
fig, ax = plt.subplots(1, 3, figsize=(12, 3.7), layout="constrained")
t = one.query("mu==0.1 and `pass`=='descending'")
ax[0].semilogx(t.km, t.analytic, label="Theory")
ax[0].scatter(t.km, t.mc, label="MC")
ax[0].set(
    xlabel="Chord scale (km)", ylabel="Pr(negative)", title="ED1 · Synthetic field"
)
t = two.query("w==0.5 and phi==0.85")
for k in ["negative", "flip"]:
    ax[1].plot(t.rho, t[k], label=k)
ax[1].set(
    xlabel="Reference correlation",
    ylabel="Frequency",
    title="ED2 · Synthetic reference",
)
for k in [1, 30]:
    t = three.query("k==@k and sigma==2 and `shift`==0")
    ax[2].plot(t.rule, t.summer, "o-", label=f"{k} days")
ax[2].set(ylabel="Summer coverage", title="ED3 · Synthetic errors")
for z in ax:
    z.legend()
    z.spines[["right", "top"]].set_visible(False)
fig.savefig(A / "figures/synthetic.png", dpi=170)
