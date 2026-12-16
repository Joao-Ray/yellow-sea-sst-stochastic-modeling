from pathlib import Path
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from src.statistics.partial_identification import lens

B = Path(__file__).resolve().parents[1]
F = B / "figures"


def read(k):
    return pd.read_csv(B / "logs" / (k + ".csv"))


navy, teal, rust, gray = "#19394f", "#007e77", "#b84f29", "#51677b"
plt.rcParams.update(
    {
        "font.size": 10,
        "text.color": navy,
        "axes.labelcolor": navy,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#afbfca",
        "xtick.color": gray,
        "ytick.color": gray,
        "axes.grid": True,
        "grid.color": "#e6edf0",
        "axes.axisbelow": True,
    }
)


def export(fig, n):
    fig.savefig(F / (n + ".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


p = read("pairs")
x = p.query(
    "era=='2026' and h==30 and pair=='SelectedRegionalAP' and group=='all'"
).iloc[0]
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
a.plot([0, 1], [x.O, x.A], c=navy, lw=2)
a.scatter([0, 1], [x.O, x.A], s=64, color=[rust, teal], zorder=3)
a.axhline(0, c=gray, lw=1)
a.scatter(x.tie_fraction, 0, c=navy, zorder=5)
a.annotate(
    "Tie at %.3f" % x.tie_fraction,
    (x.tie_fraction, 0),
    xytext=(-82, 15),
    textcoords="offset points",
)
a.set(
    xticks=[0, 0.25, 0.5, 0.75, 1],
    xlabel="AMSR2 fraction in a linear reference blend",
    ylabel="Baseline minus forecast MSE (°C²)",
    title="A   Product substitution",
)
r = np.linspace(x.r_min, x.r_min + 0.045, 301)
l, u = np.array([lens(x.O, x.A, x.G, x.R, t, t) for t in r]).T
b.fill_between(r, l, u, color=teal, alpha=0.21)
b.plot(r, l, c=teal)
b.plot(r, u, c=teal)
b.axhline(0, c=gray, lw=1)
b.axvline(x.r_tie, c=rust, lw=1.3, ls="--")
b.set(
    xlabel="Assumed common RMS budget (°C)",
    ylabel="Admissible latent margin (°C²)",
    title="B   Joint error constraints",
)
b.text(x.r_tie + 0.001, 0.11, f"Tie feasible from {x.r_tie:.4f}°C", color=rust)
export(fig, "threshold")
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9), layout="constrained")
d = read("rank").query("era=='2023-25' and h==30 and block==30")
for ax, k in zip([a, b], ["O", "A"]):
    y = d[d["product"] == k]
    im = ax.imshow(
        y[[f"r{i}" for i in range(1, 8)]], vmin=0, vmax=1, cmap="Blues", aspect="auto"
    )
    ax.grid(False)
    ax.set(
        xticks=np.arange(7),
        xticklabels=np.arange(1, 8),
        yticks=np.arange(7),
        yticklabels=y.model,
        xlabel="Bootstrap rank",
        title={"O": "A   Matched OISST", "A": "B   Nighttime AMSR2"}[k],
    )
    for i, row in enumerate(im.get_array()):
        for j, v in enumerate(row):
            if v > 0.005:
                ax.text(
                    j,
                    i,
                    f"{100*v:.1f}",
                    ha="center",
                    va="center",
                    color="white" if v > 0.55 else navy,
                    fontsize=9,
                )
export(fig, "ranks")
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
d = read("variogram").query(
    "field=='O-A' and lag==0 and part=='train' and bin>0 and km<550"
)
for (s, ax), v in d.groupby(["season", "axis"]):
    a.plot(
        v.km,
        v.gamma,
        marker=".",
        ls="-" if ax == "EW" else "--",
        c=rust if s == "JJA" else teal,
        label=s + " " + ax,
    )
a.legend(ncols=2, fontsize=8)
a.set(
    xlabel="Approximate separation (km)",
    ylabel="Semivariance (°C²)",
    title="A   Paired product difference",
)
m = pd.read_csv(B / "SIMULATION_VALIDATION.csv")
for label, c, name in [
    ("HAC_coverage", rust, "HAC"),
    ("CBB_coverage_common_draws", teal, "Circular blocks"),
]:
    v = m[(m.case == label) & m.params.str.contains("L=5.0", regex=False)]
    b.plot([0, 0.6, 0.95], v.computed, c=c, marker="o", label=name)
b.axhline(0.95, c=gray, ls="--", label="Nominal")
b.legend(fontsize=8)
b.set(
    xlabel="AR coefficient",
    ylabel="Coverage",
    ylim=(0.4, 1),
    title="B   Simulation only, 80 days",
)
export(fig, "structure")
