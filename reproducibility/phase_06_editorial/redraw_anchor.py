"""Replot Phase 5 anchor-transport source rows without changing the estimator."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "phase_05_manuscript/results/anchor_transport.csv"
with DATA.open(newline="") as stream:
    rows = list(csv.DictReader(stream))
gates = {(int(r["km"]), float(r["h"])): r for r in rows}
assert set(gates) == {(km, h) for km in (10, 20, 30) for h in (.5, 1, 3)}
assert all(float(r["held_span"]) > float(r["budget_sum"]) for r in rows)
primary = gates[(20, 3)]
budget, observed = (float(primary[k]) for k in ("budget_sum", "held_span"))
assert (round(budget, 3), round(observed, 3)) == (2.401, 3.066)
assert (int(primary["held_days"]), int(primary["held_platforms"])) == (167, 4)

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
    "font.size": 6.5, "axes.labelsize": 6.5, "axes.titlesize": 7,
    "xtick.labelsize": 6, "ytick.labelsize": 6, "axes.linewidth": .55,
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.facecolor": "white",
})
blue, orange, grey = "#0072B2", "#B44500", "#70818D"
fig = plt.figure(figsize=(183/25.4, 76/25.4))
left = fig.add_axes([.19, .245, .30, .58])
right = fig.add_axes([.63, .245, .34, .58])
for ax in (left, right):
    ax.set_xlim(0, 3.65)
    ax.set_xticks([0, 1, 2, 3])
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E0E5E8", linewidth=.48)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="x", length=2.2, width=.55, pad=3)
    ax.tick_params(axis="y", length=0, pad=5)
    ax.set_xlabel("RMS temperature difference (°C)", labelpad=4)
left.set_title("Primary match: 20 km, 3 h", loc="left", pad=6)
left.set_ylim(-.75, 1.65)
left.set_yticks([1, 0], ["Calibration limits\n(sum)", "Held-out\nproduct distance"])
for y, val, col, mark in ((1, budget, blue, "o"), (0, observed, orange, "D")):
    left.hlines(y, 0, val, color=col, linewidth=1.3, alpha=.72)
    left.plot(val, y, marker=mark, color=col, ms=4, linestyle="none")
    left.text(val+.09, y, f"{val:.3f}", va="center", color="#1F2930")
left.text(.04, .5, f"Gap: {observed-budget:.3f} °C", va="center", color="#364653")
right.set_title("All nine matching windows", loc="left", pad=6)
keys = [(km, h) for km in (10, 20, 30) for h in (.5, 1, 3)]
right.set_ylim(8.65, -.65)
right.set_yticks(range(9), [f"{km} km / {h:g} h" for km, h in keys])
right.axhspan(4.5, 5.5, color="#F1F4F6", zorder=0)
for y, gate in enumerate(keys):
    r = gates[gate]
    lo, hi = float(r["budget_sum"]), float(r["held_span"])
    right.plot([lo, hi], [y, y], color=grey, linewidth=.8)
    right.plot(lo, y, marker="o", color=blue, ms=3.6)
    right.plot(hi, y, marker="D", color=orange, ms=3.5)
for ax in (left, right):
    ax.tick_params(labelcolor="#1F2930")
handles = [
    Line2D([], [], marker="o", color=blue, linestyle="none", markersize=4, label="Sum of two calibrated limits"),
    Line2D([], [], marker="D", color=orange, linestyle="none", markersize=4, label="Held-out inter-product distance"),
]
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .033), ncol=2,
           frameon=False, handletextpad=.45, columnspacing=2)
fig.text(.032, .872, "a", weight="bold", fontsize=8)
fig.text(.515, .872, "b", weight="bold", fontsize=8)
out = HERE / "figures"
out.mkdir(exist_ok=True)
for ext in ("pdf", "svg", "png"):
    fig.savefig(out / f"Figure_4.{ext}", dpi=600)
svg = out / "Figure_4.svg"
svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
