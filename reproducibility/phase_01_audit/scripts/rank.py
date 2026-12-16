"""Post hoc checks only. Keep gaps in calendar time and do not join disconnected summers."""

from core import *
import matplotlib.pyplot as plt
from src.evaluation.publication_stats import paired_block_inference

a = pd.read_pickle(cache / "daily2023.pkl")
a.loc[(a.domain == "source") & (a.passage == "descending") & a.model.isin([
    "grid_anomaly_persistence", "eof_ar_increments", "eof_extra_trees", "eof_var_ridge"
])].pivot(index="date", columns=["h", "model"], values="mse").to_csv(L / "night_mse.csv")
a = a[(a.domain == "source") & (a.passage == "descending") & (a.h == 30)]
tree = "eof_extra_trees"
ar = "eof_ar_increments"
ap = "grid_anomaly_persistence"
x = a.pivot(index="date", columns="model", values="mse")
out = []
for base in [ap, ar]:
    delta = x[base] - x[tree]
    for block in [30, 60]:
        out.append(
            dict(
                base=base,
                block=block,
                acf1=delta.asfreq("D").autocorr(),
                acf30=delta.asfreq("D").autocorr(30),
                **paired_block_inference(x[tree], x[base], block, 1999, 20261010),
            )
        )
pd.DataFrame(out).to_csv(L / "direct_inference.csv", index=False)
rows = []
for name, idx in (
    [("all", x.index.year > 0)]
    + [(k, x.index.month.isin(v)) for k, v in cfg["seasons"].items()]
    + [(f"omit {k}", x.index.year != k) for k in [2023, 2024, 2025]]
):
    g = x[idx]
    for base in [ap, ar]:
        rows.append(
            [
                name,
                base,
                len(g),
                np.sqrt(g[tree].mean()),
                np.sqrt(g[base].mean()),
                100 * (1 - np.sqrt(g[tree].mean() / g[base].mean())),
                (g[base] - g[tree]).mean(),
            ]
        )
r = pd.DataFrame(rows, columns="stratum base n rmse baseline skill advantage".split())
r.to_csv(L / "strata.csv", index=False)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
for k, color, label, offset in [
    (ap, "#16786d", "Grid anomaly persistence", -0.12),
    (ar, "#cc592f", "EOF–AR", 0.12),
]:
    g = r[r.base == k]
    y = np.arange(len(g))
    ax.scatter(g.skill, y + offset, label=label, color=color)
    ax.set_yticks(y, g.stratum)
    bx.plot(x.index, (x[k] - x[tree]).cumsum(), color=color, label=label)
ax.axvline(0, color="gray", lw=0.8)
ax.invert_yaxis()
ax.set(xlabel="RMSE reduction (%)", title="ExtraTrees relative to each baseline")
bx.axhline(0, color="gray", lw=0.8)
bx.set(
    ylabel="Cumulative paired loss difference (°C²)",
    title="Positive values favour ExtraTrees",
)
bx.tick_params(axis="x", rotation=35)
bx.legend(frameon=False, loc="upper left")
for p in [ax, bx]:
    p.spines[["top", "right"]].set_visible(False)
fig.suptitle(
    "Independent refit   /   Nighttime AMSR2   /   30-day lead   /   Descriptive only"
)
fig.savefig(A / "figures/direct_comparison.png", dpi=180)
