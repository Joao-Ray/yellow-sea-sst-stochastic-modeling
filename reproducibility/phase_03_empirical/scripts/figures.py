"""Offline plots from tabular outputs only."""

from pathlib import Path
import numpy as np, pandas as pd, matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt

D = Path(__file__).resolve().parents[1]
L = D / "logs"
blue = "#175781"
red = "#be5036"
sea = "#00867e"
ink = "#142f48"
mpl.rcParams.update(
    {
        "svg.hashsalt": "phase3",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#b1c3c9",
        "axes.titlecolor": ink,
        "axes.labelcolor": ink,
        "axes.titleweight": "bold",
        "text.color": ink,
        "axes.prop_cycle": mpl.cycler(
            color=[
                blue,
                red,
                sea,
                "#9a6499",
                "#9b7021",
                "#33465c",
                "#488eac",
                "#7d9740",
            ]
        ),
        "pdf.fonttype": 42,
    }
)
import os

os.environ["SOURCE_DATE_EPOCH"] = "1797379200"
notes = []


def get(name):
    return pd.read_csv((D if name.isupper() else L) / (name + ".csv"))


def panel(n=2, r=1, h=3.8):
    global fig
    fig, ax = plt.subplots(r, n, figsize=(10, h), squeeze=False, layout="constrained")
    return ax.ravel()


def emit(title, source, caption):
    i = f"{len(notes)+1:02d}"
    fig.suptitle(
        i + "    " + title,
        fontsize=14,
        fontweight="bold",
        horizontalalignment="left",
        x=0.02,
        color=ink,
    )
    for ext in ["png", "pdf", "svg"]:
        path = D / "figures" / f"{i}.{ext}"
        fig.savefig(path, dpi=320)
        if ext == "svg":
            path.write_text("".join(line.rstrip() + "\n" for line in path.read_text().splitlines()))
    notes.append(dict(id=i, title=title, source=source, caption=caption))
    print(i, flush=True)
    plt.close(fig)


def mapit(ax, d, col, label, pal="viridis", vmin=None, vmax=None):
    m = d.pivot(index="lat", columns="lon", values=col).reindex(index=ys, columns=xs)
    p = ax.pcolormesh(xs, ys, m, shading="nearest", vmin=vmin, vmax=vmax, cmap=pal)
    ax.set_xticks([118, 121, 124, 127])
    ax.set(aspect=1.24, title=label, xlabel="Longitude (°E)", ylabel="Latitude (°N)")
    fig.colorbar(p, ax=ax, shrink=0.75)


geo = get("geography")
xs = np.arange(geo.lon.min(), geo.lon.max() + 0.01, 0.25)
ys = np.arange(geo.lat.min(), geo.lat.max() + 0.01, 0.25)
axes = panel(3, h=4.5)
for a, k, t in zip(
    axes,
    ["depth", "cold_days", "coverage"],
    ["Depth (m)", "Cold-layer days", "Night availability"],
):
    mapit(a, geo, k, t)
axes[0].plot([121.5, 121.5], [37, geo.lat.max()], color="white", ls="--")
axes[0].axhline(37, color="white", ls="--")
emit(
    "Environmental strata and sampling   /   2023–25",
    "geography",
    "Dashed geographic cuts. ETOPO1 depth, summer GLORYS screen counts and raw RSS valid fraction. Zero counts include unassessable cells. White denotes absent values or outside grid.",
)
m = get("MONTHLY_RANKING_RESULTS")
models = m.model.unique()
for k, pal, limit, lab in [
    ("skill_AP", "RdBu", 20, "RMSE skill against anomaly persistence (%)"),
    ("rank_change_vs_O", "PuOr", 4, "Rank change from matched OISST to night AMSR2"),
]:
    axes = panel(1, 3, 8)
    for ax, h in zip(axes, [1, 7, 30]):
        mat = (
            m.query("h==@h and product=='A'")
            .pivot(index="model", columns="month", values=k)
            .loc[models]
            .values
        )
        p = ax.imshow(mat, aspect="auto", cmap=pal, vmin=-limit, vmax=limit)
        ax.set(
            xticks=range(12),
            xticklabels=range(1, 13),
            yticks=range(8),
            yticklabels=models,
            title=f"Night AMSR2   /   {h} d",
        )
        for (j, i), x in np.ndenumerate(mat):
            ax.text(
                i,
                j,
                f"{round(x)}",
                ha="center",
                va="center",
                color="white" if abs(x) > limit * 0.62 else ink,
            )
        fig.colorbar(p, ax=ax, extend="both")
    emit(
        lab,
        "MONTHLY_RANKING_RESULTS",
        "2023–25 point estimates by target month. Colour saturates at scale limits. Positive skill favours the model. Positive rank change indicates a worse rank.",
    )
grid = get("grid_scores").query("h==30 and product=='A' and n>=30")
for a, k in zip(panel(4, 2, 7), models):
    mapit(a, grid[grid.model == k], "rmse", k, "viridis", 0, 5)
emit(
    "Night AMSR2   /   30 d RMSE by model (°C)",
    "grid_scores",
    "At least 30 observed days per cell during 2023–25. Scale saturates at 5°C. White cells excluded.",
)
r = get("radii")
for a, k, t in zip(
    panel(3, h=4.3), ["D_O", "D_A", "shift"], ["OISST", "AMSR2", "AMSR2 − OISST"]
):
    mapit(a, r.assign(shift=r.D_A - r.D_O), k, t, "RdBu", -1, 1)
emit(
    "EOF-AR minus ExtraTrees   /   30 d MSE (°C²)",
    "radii",
    "Matched 2023–25 cells with ≥30 days. Blue favours Tree in first two panels. Colour clips at ±1.",
)
d = get("DIRECT_MODEL_COMPARISON")


def whisker(ax, x, labels):
    for i, (_, row) in enumerate(x.iterrows()):
        ax.plot([row.lo, row.hi], [i, i], color=blue, lw=2)
        ax.scatter(row.D, i, color=red, zorder=5)
    ax.axvline(0, ls=":", color=ink)
    ax.set(yticks=range(len(x)), yticklabels=labels, xlabel="MSE advantage (°C²)")


for ax, yr in zip(panel(), ["dev", "2026"]):
    z = d.query("era==@yr and block==60 and method=='circular' and subset=='all'")
    whisker(ax, z, ["AMSR2", "OISST paired", "OISST full"])
    ax.set_title("2023–25" if yr == "dev" else "Jan–Aug 2026")
emit(
    "Does the sign persist across verification products?",
    "DIRECT_MODEL_COMPARISON",
    "Tree versus EOF-AR at 30 d. Positive favours Tree. Paired calendar bootstrap percentile 95% intervals, circular 60 d. Periods differ in seasonal support.",
)
a, b = panel()
z = get("PARTIAL_IDENTIFICATION_RESULTS").query(
    "era=='dev' and h==30 and pair=='TreeEOF' and group=='all' and ratio>=0.5"
)
for k in ["CS", "intersection", "lens", "outer"]:
    a.plot(z.ratio, z[k + "_width"], ".-", label=k)
    b.plot(z.ratio, z[k + "_lo"], ".-", label=k)
a.legend()
a.set_ylabel("Width (°C²)")
b.set_ylabel("Lower endpoint (°C²)")
b.axhline(0, color=ink, ls=":")
for ax in [a, b]:
    ax.set_xlabel("Assumed radius / product RMS gap")
emit(
    "Identification depends on the assumed radius",
    "PARTIAL_IDENTIFICATION_RESULTS",
    "Tree vs EOF, matched OISST and AMSR2, 30 d, 2023–25. At half the gap the balls touch. Outer interval incorporates four-moment uncertainty.",
)
for a, k, t in zip(
    panel(3, h=4.2),
    ["r_min", "r_tie", "gap"],
    ["Compatibility (°C)", "Tie (°C)", "Difference (°C)"],
):
    mapit(a, r.assign(gap=r.r_tie - r.r_min), k, t)
emit(
    "Radii for matched products   /   30 d",
    "radii",
    "Separate colour scales. Observed cells with ≥30 days, Tree vs EOF, 2023–25. Radii are sensitivity thresholds.",
)
x = (
    get("variogram")
    .query(
        "field=='gap' and season=='DJF' and mode=='year' and fold==2 and stage=='test' and lag==0 and axis==1"
    )
    .sort_values("km")
)
a, b = panel()
a.scatter(x.km, x.gamma, s=24)
a.set_ylabel("Semivariance (°C²)")
b.scatter(x.km, x["cov"], c=ink, label="Held out")
for k in ["exp", "gauss", "matern32", "mix"]:
    b.plot(x.km, x[k], label=k)
b.legend()
b.set_ylabel("Covariance (°C²)")
for ax in [a, b]:
    ax.set_xlabel("Mean separation (km)")
emit(
    "Winter product gap   /   held-out 2025",
    "variogram",
    "OISST minus AMSR2. Predominantly east–west bins at zero lag. Curves use fits trained in 2023–24. No instrument interpretation.",
)
a, b = panel()
for key, x in get("density").query("source=='A' and h==30").groupby("model"):
    a.plot(x.center, x.density, label=key)
    b.plot(x.normal, x.residual, label=key)
a.legend(ncol=1, loc="upper right", fontsize=7)
a.set(xlabel="Forecast minus product (°C)", ylabel="Density (1/°C)")
b.plot([-3, 3], [-3, 3], ":", color=ink)
b.set(xlabel="Normal quantile", ylabel="Standardised residual")
emit(
    "Night AMSR2 residuals   /   30 d",
    "density",
    "Cell-days in 2023–25. Histograms display ±10°C. QQ probabilities run from 0.001 to 0.999.",
)
z = get("DELAY_SENSITIVITY_RESULTS").query("era=='2023-25' and product=='A'")
for a, h in zip(panel(3), [1, 7, 30]):
    for key, x in z[z.h == h].groupby("model"):
        a.plot(x.delay, x.rmse, ".-", label=key)
    a.set(xlabel="Additional delay (d)", ylabel="RMSE (°C)", title=f"Lead {h} d")
a.legend(fontsize=7, ncol=2)
emit(
    "Archive sensitivity   /   night AMSR2",
    "DELAY_SENSITIVITY_RESULTS",
    "2023–25. Input age equals lead plus additional delay. Climatology is date-only. Curves connect measured settings.",
)
z = get("zones").query("era=='dev'").set_index("zone")
for a, keys, labs, title in zip(
    panel(),
    [["MLD1", "MLD2", "MLD3"], ["shallow", "shelf", "deep"]],
    [["<10", "10–30", "≥30"], ["<30", "30–60", "≥60"]],
    ["Mixed-layer depth (m)", "Water depth (m)"],
):
    a.bar(labs, z.loc[keys].daily_flip * 100, color=[sea, blue, ink])
    a.set(xlabel=title, ylabel="Days with opposite signs (%)", ylim=(0, 35))
emit(
    "Sign disagreement within depth strata",
    "zones",
    "Tree vs EOF, 30 d in 2023–25. Daily spatial mean MSE differences against OISST and AMSR2, paired only. Day sets vary.",
)
a, b = panel()
z = get("events").query("h==30 and source=='A'")
for ax, k, t in [(a, "rmse", "RMSE (°C)"), (b, "bias", "Signed bias (°C)")]:
    z.pivot(index="model", columns="event", values=k).plot.bar(ax=ax, rot=50)
    ax.set(ylabel=t, xlabel="")
    ax.axhline(0, color=ink, lw=0.6)
emit(
    "Thermal extremes   /   night AMSR2",
    "events",
    "2023–25, 30 d. Events selected using OISST against a short 2010–19 seasonal baseline. Only 88 days with cold matches.",
)
z = get("calibration").query("model=='Tree' and h==30")
for ax, k, t in zip(panel(), ["coverage", "width"], ["Coverage", "Width (°C)"]):
    z.pivot(index="group", columns="calibration", values=k).plot.bar(
        ax=ax, rot=25, legend=k == "width"
    )
    ax.set(ylabel=t, xlabel="")
    if k == "coverage":
        ax.axhline(0.95, color=red, ls=":")
emit(
    "Interval calibration   /   ExtraTrees at 30 d",
    "calibration",
    "OISST grid, 16 Feb 2023 through 2025. Dotted line at 95%. Block maxima target a different joint event.",
)
a, b = panel()
x = d.query("prod=='A' and era=='dev' and subset=='all'")
whisker(a, x, x.method + " " + x.block.astype(str))
x = d.query("prod=='A' and era=='dev' and subset!='all'")
whisker(b, x, x.subset)
emit(
    "Paired loss uncertainty   /   night AMSR2",
    "DIRECT_MODEL_COMPARISON",
    "Tree vs EOF, 30 d, 2023–25. Pointwise 95% percentile intervals by bootstrap method and block length, then 60 d circular resampling by subset.",
)
for a, h in zip(panel(3), [1, 7, 30]):
    for p, x in m.query("model=='Tree' and h==@h").groupby("product"):
        a.plot(x.month, x.D_vs_EOF, ".-", label=p)
    a.axhline(0, color=ink, ls=":")
    a.set(
        xlabel="Month",
        ylabel="MSE advantage (°C²)",
        title=f"Lead {h} d",
        xticks=[1, 4, 7, 10, 12],
    )
a.legend(fontsize=7)
emit(
    "Annual cycle   /   ExtraTrees relative to EOF-AR",
    "MONTHLY_RANKING_RESULTS",
    "2023–25. O_full covers the whole region. O_match and A share support. OSTIA uses available paired cells.",
)
z = pd.read_csv(D.parent / "phase_01_audit/logs/intervals.csv").query(
    "h==7 and period=='2026' and season!='all'"
)
for a, k, t in zip(panel(), ["coverage", "score"], ["Coverage", "Interval score (°C)"]):
    for key, x in z.groupby("model"):
        a.plot(
            x.season,
            x[k],
            "o-",
            label="Anomaly persistence" if key == "persistence" else "Regional AR",
        )
    a.set_ylabel(t)
    a.legend()
    if k == "coverage":
        a.axhline(0.95, ls="--", color=ink)
emit(
    "Figure 4b–c correction   /   regional seven-day intervals",
    "../phase_01_audit/logs/intervals",
    "January–August 2026. DJF excludes December. The stored persistence series is anomaly persistence.",
)

axes = panel(1, 3, 8)
for a, h in zip(axes, [1, 7, 30]):
    mat = (
        m.query("h==@h and product=='A'")
        .pivot(index="model", columns="month", values="rank")
        .loc[models]
        .values
    )
    p = a.imshow(mat, cmap="viridis_r", vmin=1, vmax=8, aspect="auto")
    a.set(
        xticks=range(12),
        xticklabels=range(1, 13),
        yticks=range(8),
        yticklabels=models,
        title=f"Night AMSR2   /   {h} d",
    )
    for (j, i), x in np.ndenumerate(mat):
        a.text(
            i, j, f"{x:g}", ha="center", va="center", color="white" if x > 4 else ink
        )
    fig.colorbar(p, ax=a)
emit(
    "Monthly RMSE ranks   /   2023–25",
    "MONTHLY_RANKING_RESULTS",
    "Rank 1 indicates lowest RMSE on available shared night support. Descriptive, with marginal bootstrap ranges in the data table.",
)
a = panel(1, h=3)[0]
rows = []
for h in [1, 7, 30]:
    mat = m.query("h==@h and model=='Tree'").pivot(
        index="month", columns="product", values="D_vs_EOF"
    )
    rows.append((np.sign(mat.O_match) - np.sign(mat.A)) / 2)
p = a.imshow(rows, aspect="auto", vmin=-1, vmax=1, cmap="RdBu")
a.set(
    xticks=range(12),
    xticklabels=range(1, 13),
    yticks=range(3),
    yticklabels=["1 d", "7 d", "30 d"],
    xlabel="Target month",
)
fig.colorbar(p, ax=a, ticks=[-1, 0, 1]).ax.set_yticklabels(
    ["to Tree", "same sign", "to EOF"]
)
emit(
    "Monthly point reversals   /   matched OISST to night AMSR2",
    "MONTHLY_RANKING_RESULTS",
    "2023–25. Colours identify the preferred model after a sign change. White denotes unchanged sign. No test of a population reversal.",
)
pd.DataFrame(notes).to_csv(D / "figures/captions.csv", index=False)
