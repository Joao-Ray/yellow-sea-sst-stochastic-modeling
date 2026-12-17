"""Render the equal-budget figure and summarize gaps in candidate coverage."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd


STYLES = {
    "A": {"color": "#555967", "linestyle": "--", "marker": "o"},
    "B": {"color": "#a6500e", "linestyle": ":", "marker": "D"},
    "C": {"color": "#006883", "linestyle": "-", "marker": "s"},
}
LABEL = {"A": "A   Random (128 seeds)", "B": "B   Product disagreement",
         "C": "C   Expected width reduction"}


def gaps(private, results):
    ledger = pd.read_pickle(private / "ledger.pkl").query("partition == 'held'")
    candidates = pd.read_pickle(private / "candidates.pkl").query("partition == 'held'")
    alias = candidates.drop_duplicates("platform").set_index("platform").alias.to_dict()
    missing = sorted(set(ledger.platform) - set(alias))
    alias.update({tag: f"G{i:02d}" for i, tag in enumerate(missing, 1)})
    records = []
    for tag, f in ledger.groupby("platform"):
        selected = candidates[candidates.platform.eq(tag)]
        for month in range(1, 13):
            block = f[f.date.dt.month.eq(month)]
            s = selected[selected.date.dt.month.eq(month)]
            records.append(dict(platform=alias[tag], type_code=int(f.platform_type.iloc[0]),
                month=f"2025-{month:02d}", nearby_qc_records=len(block),
                valid_rss_records=int(np.isfinite(block.A).sum()),
                two_products_in_time=int(block.matched_products.sum()),
                with_both_frozen_forecasts=int((block.matched_products & block.matched_forecasts).sum()),
                candidate_days=len(s)))
    pd.DataFrame(records).sort_values(["platform", "month"]).to_csv(results / "coverage_gaps.csv", index=False)


def make_figure(results):
    curves = pd.read_csv(results / "budget_curves.csv").query(
        "design == 'platform' and deleted_block == -1 and mode == 'box'")
    costs = pd.read_csv(results / "cost_by_seed.csv").query("mode == 'box'")
    n = int(curves.spend_total.max())
    eligible = int(curves.resolved_cases.max())
    all_cases = int(curves.cases.max())
    if eligible:
        raise ValueError("This figure's missing-reference annotation requires zero resolved reference cases")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
        "axes.spines.right": False, "axes.spines.top": False,
        "axes.edgecolor": "#777e85", "axes.labelcolor": "#222a2d",
        "xtick.color": "#363e45", "ytick.color": "#363e45",
        "axes.titlesize": 11, "axes.titleweight": "bold", "pdf.fonttype": 42,
        "hatch.linewidth": 0.55, "savefig.facecolor": "white"})
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.25),
                             gridspec_kw={"height_ratios": [1.05, 1]})
    ax_a, ax_b, ax_c, ax_d = axes.flat
    fig.subplots_adjust(left=.121, right=.962, bottom=.148, top=.764, wspace=.39, hspace=.64)

    for ax in (ax_a, ax_b, ax_c, ax_d):
        ax.set_xlim(-4, n + 4)
        ax.set_xticks([0, 50, 100, 150, 200])
        ax.set_axisbelow(True)
    for ax in (ax_a, ax_b, ax_c):
        ax.grid(axis="y", color="#dce2e7", linewidth=.7)
        ax.tick_params(axis="both", length=3)

    for strategy, style in STYLES.items():
        c = curves[curves.strategy.eq(strategy)].sort_values("spend_total")
        ax_a.plot(c.spend_total, c.width, linewidth=1.55, markersize=3.0, **style)
        ax_b.step(c.spend_total, c.declared_fraction, where="post",
                  label=LABEL[strategy], linewidth=1.55, markersize=3.0, **style)

    ax_a.set_ylim(0, None)
    ax_a.set_ylabel("Mean width (°C²)")
    ax_b.set_ylim(-.025, 1.05)
    ax_b.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax_b.set_ylabel("Share of platform cases")
    for ax in (ax_a, ax_b, ax_d):
        ax.set_xlabel("Readings revealed across the four platforms")
    ax_b.axvline(49, color="#a7b1b8", linewidth=.6, zorder=0)
    ax_b.annotate("49 readings", (49, .53), xytext=(65, .40), color="#424c52",
                  arrowprops={"arrowstyle": "-", "color": "#909ba1", "lw": .7}, fontsize=8)

    for j, case in enumerate(["H01", "H02", "H03", "H04", "all_held"]):
        f = costs[costs.case.eq(case)]
        for delta, (strategy, style) in zip((.22, 0, -.22), STYLES.items()):
            values = f.loc[f.strategy.eq(strategy), "first_declaration"]
            y = 4 - j + delta
            if strategy == "A":
                ax_c.hlines(y, values.min(), values.max(), color=style["color"], linewidth=.9)
            ax_c.plot(values.median(), y, marker=style["marker"], color=style["color"],
                      markersize=5, clip_on=False)
    ax_c.set_yticks([4, 3, 2, 1, 0], ["H01", "H02", "H03", "H04", "Pooled"])
    ax_c.set_ylim(-.5, 4.55)
    ax_c.set_xlabel("Readings revealed in each case")
    ax_c.axhline(.5, color="#c1c8cf", linewidth=.8)

    labels = ["Correct / resolved", "Wrong / resolved", "Wrong / declared\n   and resolved"]
    for i in range(3):
        ax_d.add_patch(Rectangle((0, i - .27), n, .54, facecolor="#f0f3f5",
                    edgecolor="#b6c0c7", hatch="////", linewidth=.65))
        ax_d.text(n / 2, i, "Unavailable", va="center", ha="center", color="#414951",
                  fontsize=8, bbox={"facecolor": "#f0f3f5", "edgecolor": "none", "pad": 1.3})
    ax_d.set_yticks([2, 1, 0], labels, fontsize=8)
    ax_d.set_ylim(-.55, 2.55)
    ax_d.spines["left"].set_visible(False)
    ax_d.tick_params(axis="y", length=0)

    for letter, ax, title in [
        ("a", ax_a, "Width of the ranking interval"),
        ("b", ax_b, "Intervals excluding zero"),
        ("c", ax_c, "First exclusion of zero"),
        ("d", ax_d, "Reference-based rates"),
    ]:
        ax.set_title(f"{letter}    {title}", loc="left", pad=10)

    fig.text(.121, .948, "Forecast ranking under equal observation budgets",
             fontsize=19, fontweight="bold", color="#192b33")
    fig.text(.122, .906, "Yellow–Bohai Sea  ·  2025 retrospective holdout  ·  "
             "30-day ExtraTrees vs EOF–AR", fontsize=10, color="#50606a")
    handles = [Line2D([0], [0], label=LABEL[k], markersize=4, linewidth=1.6, **v)
               for k, v in STYLES.items()]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.115, .874),
               ncol=3, frameon=False, columnspacing=1.65)
    fig.text(.121, .047, f"Box [−3, 35] °C. A shows seed means in a–b and the median and full seed range in c. "
             f"Stable reference directions in d: {eligible}/{all_cases}.",
             fontsize=8, color="#55626a")
    fig.savefig(results / "budget_main.png", dpi=300)
    fig.savefig(results / "budget_main.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results")
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    if args.private:
        gaps(args.private, args.out)
    make_figure(args.out)
