"""Build publication views from the committed numerical summaries."""

from common import PHASE, RESULTS
import os
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
os.environ["SOURCE_DATE_EPOCH"] = "1797379200"
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1 import make_axes_locatable

plt.rcParams.update(
    {
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.labelcolor": "#1e354a",
        "text.color": "#193849",
        "axes.prop_cycle": plt.cycler(
            color=["#11736f", "#aa4c35", "#3c75a5", "#82658a", "#b28432"]
        ),
        "svg.hashsalt": "phase6",
        "pdf.fonttype": 42,
    }
)
teal = "#11736f"
orange = "#aa4c35"
blue = "#3c75a5"
muted = "#94a1ac"
catalog = []


def data(name):
    return pd.read_csv(RESULTS / (name + ".csv"))


def begin(titles):
    fig, axes = plt.subplots(
        1, len(titles), figsize=(8.9, 3.45), layout="constrained", squeeze=False
    )
    for a, t in zip(axes[0], titles):
        a.set_title(t, loc="left", pad=9)
        a.grid(axis="y", alpha=0.17)
    return fig, axes[0]


def finish(fig, k, source, caption):
    for ext in ["pdf", "svg", "png"]:
        p = PHASE / "figures" / f"Figure_{k}.{ext}"
        fig.savefig(p, dpi=360)
        if ext == "svg":
            p.write_text("".join(x.rstrip() + "\n" for x in p.read_text().splitlines()))
    plt.close(fig)
    catalog.append(dict(figure=k, source=source, caption=caption))


# 1. Observational compatibility and its point-estimate boundaries.
f, (a, b) = begin(["a   Platform and calendar holdout", "b   Budget requirements"])
z = (
    data("anchor_holdouts")
    .set_index("fold")
    .loc[["original", "year2023", "year2024", "year2025", "band_north", "band_south"]]
)
labs = ["joint holdout", "2023", "2024", "2025", "north", "south"]
y = np.arange(len(labs))
a.barh(y, z.rO + z.rA, color=teal, alpha=0.6, label="Sum of archived limits")
a.scatter(z.R, y, c=orange, s=25, label="Held product RMS", zorder=5)
a.set(yticks=y, yticklabels=labs, xlabel="Temperature scale (°C)")
a.invert_yaxis()
a.legend(frameon=False, fontsize=8, loc="lower right")
z = data("empirical_diagram").query("region=='Yellow–Bohai'")
b.scatter(z.r_min, z.r_tie, c=blue, s=30)
for i, row in enumerate(z.itertuples()):
    x, y = row.r_min, row.r_tie
    b.annotate(
        row.group,
        (x, y),
        xytext=(6, 10 if i % 2 == 0 else -11),
        textcoords="offset points",
        fontsize=8,
    )
b.plot([0.59, 1.01], [0.59, 1.01], ls=":", c=muted)
b.set(xlabel="Compatibility radius (°C)", ylabel="Tie radius (°C)")
finish(
    f,
    1,
    "anchor_holdouts.csv; empirical_diagram.csv",
    "Nighttime iQuam-matched samples and reconstructed Yellow–Bohai 30-day contrasts. The radii are required thresholds for a common field. The right panel uses only observed support.",
)
# 2. State diagnostics.
f, (a, b) = begin(["a   Held-year prediction", "b   Joint year and region holdout"])
z = data("state_prediction")
labels = ["calendar + position", "physical covariates", "+ support and forecast gap"]
for ax, g in [(a, ["time"]), (b, ["region_0", "region_1", "region_2"])]:
    for k, (method, t) in enumerate(zip(z.method.unique(), labels)):
        sub = z[(z.fold.isin(g)) & (z.method == method)]
        ax.bar(np.arange(len(g)) + (k - 1) * 0.24, sub.daily_rmse, width=0.22, label=t)
    ax.set(
        ylabel="RMSE of daily shift (°C²)",
        xticks=range(len(g)),
        xticklabels={"time": ["2025"], "region_0": ["Bohai", "North", "South"]}[g[0]],
        ylim=(0, 1.85),
    )
a.legend(frameon=False, fontsize=8)
finish(
    f,
    2,
    "state_prediction.csv; state_daily.csv",
    "Predicted daily change in the Tree–EOF margin when changing from OISST to nighttime AMSR2. Training 2023–24. Testing 333 common nights in 2025 or respective geographic subsets. Physical fields are retrospective.",
)
# 3. Latent generators.
f, (a, b) = begin(["a   Shared errors", "b   Shared errors and drift"])
for ax, law in [(a, "shared"), (b, "shifted")]:
    t = data("latent_models").query("scenario==@law")
    lab = [
        "Proxy mean",
        "Triple proxy",
        "IID Bayes",
        "Separable GP",
        "State space",
        "Correlated GP",
        "Anchored GP",
    ]
    ax.barh(np.arange(len(t)), t.coverage * 100, color=[muted] * 6 + [teal])
    ax.axvline(95, ls=":", c=orange)
    ax.set(
        yticks=range(len(t)),
        yticklabels=lab,
        xlabel="Known-truth interval coverage (%)",
        xlim=(0, 106),
    )
    ax.invert_yaxis()
finish(
    f,
    3,
    "latent_models.csv; synthetic_budget.csv",
    "Synthetic latent truth, 1,200 fields per law. No ocean estimate of latent truth is plotted. Anchors in this experiment have simulated, independent and known error.",
)
# 4. Phase diagram.
f, (a, b) = begin(
    ["a   Lower dependence and full coverage", "b   Persistent and quarter coverage"]
)
d = data("phase_diagram")
for ax, c, ar in [(a, 1.0, 0.3), (b, 0.25, 0.95)]:
    q = d.query(
        "length==180 and rho==0.75 and state=='stratified' and coverage_fraction==@c and ar==@ar"
    ).sort_values(["sigma", "D"])
    m = q.pivot(index="sigma", columns="D", values="correct")
    im = ax.imshow(m, origin="lower", vmin=0, vmax=1, aspect="auto", cmap="YlGnBu")
    for i, (_, r) in enumerate(m.iterrows()):
        for j, v in enumerate(r):
            ax.text(
                j,
                i,
                f"{v:.0%}",
                ha="center",
                va="center",
                color=("white" if v > 0.5 else "#183449"),
            )
    ax.set(
        xticks=range(len(m.columns)),
        xticklabels=m.columns,
        yticks=range(len(m)),
        yticklabels=m.index,
        xlabel="Population margin (°C²)",
        ylabel="Projected measurement scale (°C²)",
    )
    cax = make_axes_locatable(ax).append_axes("right", size="3%", pad=0.10)
    figbar = f.colorbar(im, cax=cax)
    figbar.set_label("Correct declaration")
finish(
    f,
    4,
    "phase_diagram.csv",
    "Synthetic design slices, 1,000 Gaussian draws per condition. Other fixed settings are 180 km spatial scale, 0.75 cross-product error correlation and the specified stratified bias. Text labels report correct declarations. Budget feasibility uses the separate temperature-scale scenario described in the manuscript.",
)
# 5. Ocean process diagnostic.
f, (a, b) = begin(
    ["a   Signs and magnitudes of monthly proxies", "b   Unattributed difference"]
)
z = data("heat_budget").query("group=='all'")
x = np.arange(len(z))
for col, name in [
    ("storage", "Surface change"),
    ("advection", "Horizontal transport"),
    ("surface_flux", "Regional heat forcing"),
]:
    a.plot(x, z[col], label=name, lw=1.2)
a.legend(frameon=False, fontsize=8)
b.fill_between(
    x,
    z.proxy_min,
    z.proxy_max,
    color=blue,
    alpha=0.2,
    label="Flux and depth sensitivity",
)
b.plot(x, z.residual_proxy, c=orange, label="Difference")
b.legend(frameon=False, fontsize=8)
for ax in [a, b]:
    ax.axhline(0, lw=0.6, c=muted)
    ax.set(
        xticks=x[::6],
        xticklabels=z.month.iloc[::6],
        ylabel="Temperature tendency (°C d⁻¹)",
    )
    ax.tick_params(axis="x", rotation=20, labelsize=7)
finish(
    f,
    5,
    "heat_budget.csv",
    "34 months. GLORYS surface change and transport plus NCEP/NCAR regional flux divided by GLORYS mixed-layer thickness. Shading varies flux by ±20 W m⁻² and thickness by ±20%. No vertical closure.",
)
# 6. Geographic transfer.
f, (a, b) = begin(["a   Kuroshio Extension tile", "b   Mediterranean tile"])
for ax, label in [(a, "Kuroshio"), (b, "Mediterranean")]:
    s = data("cross_region").query("region==@label and age==0 and support=='paired'")
    y = np.arange(len(s))
    ax.errorbar(
        s.D,
        y,
        xerr=[s.D - s.lo, s.hi - s.D],
        fmt="o",
        c=teal,
        label="OISST and 95% block interval",
    )
    ax.scatter(s.D_alt, y + 0.13, c=orange, marker="D", s=20, label="OSTIA")
    ax.axvline(0, c=muted, ls=":")
    ax.set(
        xlabel="Ridge minus ExtraTrees MSE (°C²)",
        yticks=y,
        yticklabels=s["mode"],
        xlim=(-3.8, 1.0),
    )
a.legend(frameon=False, fontsize=7)
finish(
    f,
    6,
    "cross_region.csv; region_daily.csv",
    "Two geographic holdouts, 36 cells and 1,096 matched calendar days per tile. Test intervals are retrospective individual intervals from 60-day circular blocks. The primary two-tile Holm-adjusted p values are reported in the source table.",
)
# 7. Extreme interval calibration.
f, (a, b) = begin(["a   2025 retest", "b   January–August 2026"])
for ax, yr in [(a, 2025), (b, 2026)]:
    s = data("extreme_intervals").query("year==@yr and group in ['all','cold']")
    for group, r in s.groupby("group"):
        ax.errorbar(
            r.width,
            r.coverage * 100,
            yerr=[100 * (r.coverage - r.lo).clip(0), 100 * (r.hi - r.coverage).clip(0)],
            fmt="o",
            label=group,
            alpha=0.87,
        )
    for r in s.query(
        "group=='cold' and method in ['fixed','state_quantile','block14max']"
    ).itertuples():
        ax.annotate(
            r.method.replace("_", " "),
            (r.width, 100 * r.coverage),
            xytext=(4, -10),
            textcoords="offset points",
            fontsize=7,
        )
    ax.axhline(95, ls=":", c=muted)
    ax.set(
        xlim=(4.65, 10.6),
        ylim=(29, 104),
        xlabel="Mean width (°C)",
        ylabel="Coverage (%)",
    )
a.legend(frameon=False, fontsize=8, loc="lower right")
finish(
    f,
    7,
    "extreme_intervals.csv; extreme_daily.csv",
    "Archived, 46-day input age. Event climatology and cold-cell counts are recorded in the source table. Calendar block percentile intervals include whole spatial fields.",
)
# 8. Equal cost designs.
f, (a, b) = begin(
    ["a   Conditional value at equal cost", "b   Coverage under process shift"]
)
z = data("network")
q = z.groupby(["method", "law"]).mean(numeric_only=True).reset_index()
order = ["random", "uniform", "front", "state", "uncertainty", "robust"]
rows = [q[(q.method == k) & (q.law == "design")].iloc[0] for k in order]
a.barh(order, [r.width for r in rows], color=teal)
a.set(xlabel="Directional 95% interval width (°C²)", xlim=(0, 1.35))
a.invert_yaxis()
for j, (law, name) in enumerate(
    [("design", "Assumed law"), ("persistent_biased", "Shifted process")]
):
    rows = [q[(q.method == k) & (q.law == law)].iloc[0] for k in order]
    b.barh(
        np.arange(len(order)) + (j - 0.5) * 0.26,
        [r.coverage * 100 for r in rows],
        height=0.24,
        label=name,
    )
b.set(xlabel="Coverage (%)", yticks=range(len(order)), yticklabels=order, xlim=(0, 108))
b.invert_yaxis()
b.axvline(95, ls=":", c=muted)
b.legend(frameon=False, fontsize=8, loc="lower right")
finish(
    f,
    8,
    "network.csv; network_layout.csv",
    "Synthetic network comparison. Every layout costs 30 observation units. Random averages 30 layouts. Process shifts combine slower decay, greater shared error and an offset.",
)
pd.DataFrame(catalog).to_csv(PHASE / "figures" / "CAPTIONS.csv", index=False)
print("Generated", len(catalog), "plates in PDF, SVG and PNG")
