"""Redraw all active evidence plates from the frozen Phase 6A and 7 plot constructors."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

from matplotlib import pyplot as plt
from matplotlib.quiver import QuiverKey
from matplotlib.contour import QuadContourSet
from matplotlib.markers import MarkerStyle
from matplotlib.text import Annotation, Text
from cartopy.mpl.feature_artist import FeatureArtist
from cartopy.mpl.geoaxes import GeoAxes
from cartopy.mpl.gridliner import Gridliner

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parents[1]
SKILL = ROOT / ".agents/skills/nature-figure/scripts"
sys.path.insert(0, str(SKILL))
from audit_panel_alignment import require_matplotlib_panel_alignment
from audit_figure_collisions import audit_pdf

BASE = PHASE.parent / "phase_06a_figure_upgrade/scripts/plot_figures.py"
NEW = PHASE.parent / "phase_07_robust_identifiability/scripts/figures.py"

# A row expresses a common visual comparison. Other rows have independent
# data geometry. IDs are the panels' published reading order.
ROWS = {
    "Figure_1": ("abc",), "Figure_2": ("abc", "def"), "Figure_3": ("ab",),
    "Figure_4": (), "Figure_5": ("abc",), "Figure_6": ("cd",),
    "Extended_Data_1": ("abcd", "ef"), "Extended_Data_2": ("ab", "cd"),
    "Extended_Data_3": ("ab",), "Extended_Data_4": ("ab",),
    "Extended_Data_5": ("ab",), "Extended_Data_6": ("ab", "cd"),
    "Figure_A": ("ab",), "Figure_B": ("ab", "cd"), "Figure_C": ("abc",),
    "Figure_D": ("abc",), "Figure_E": ("ab",),
}
ORDER = {"Figure_6": "acdb", "Extended_Data_2": "cdab"}
COLUMNS = {
    "Figure_2": ("ad", "be", "cf"), "Figure_4": ("bc",), "Extended_Data_2": ("ac", "bd"),
    "Figure_B": ("ac", "bd"),
}
SHORT = {
    "Figure_1": ["Shelf depth", "Foundation SST · 15 Aug 2024", "Surface current · Aug 2024"],
    "Figure_2": ["OISST", "Nighttime AMSR2", "OSTIA on common grid",
                 "EOF–AR error", "ExtraTrees error", "Product-switch contrast"],
    "Figure_4": ["Nighttime retrieval support", "Joint platform and year holdout", "One-axis and joint holdouts"],
    "Figure_5": ["False declarations at a tie", "Correct declarations", "95% interval coverage"],
    "Figure_6": ["Training and holdout regions", "Standardized Mediterranean contrast",
                 "Forecast contrast by tile and product", "Paired product change"],
    "Extended_Data_1": ["February", "May", "August", "November",
                        "Area with lower ExtraTrees MSE", "2025 product-switch diagnostics"],
    "Extended_Data_2": ["February 2024 · GLORYS12 A–A′", "August 2024 · GLORYS12 A–A′",
                        "Mixed-layer tendency proxies", "Unattributed tendency"],
    "Extended_Data_6": ["2025 · 3,991 cold cell-days", "Jan–Aug 2026 · 1,016 cold cell-days",
                        "Cold-event scores · 2025", "Cold-event scores · Jan–Aug 2026"],
    "Figure_B": ["February 2024 · GLORYS12", "August 2024 · GLORYS12",
                 "Raw monthly values", "Leave-year-out month anomalies"],
    "Figure_C": ["Risk and correct calls", "Abstention cost", "Calendar-length power"],
    "Figure_D": ["Coverage under shift", "Correct calls under shift", "Nominal information gain"],
}

# Physical axes rectangles in mm. Change position and scale only. Native
# spatial coordinates, statistical marks, intervals and values come from the
# archived constructors.
RECTS = {
    "Figure_1": {"a": (13, 29, 48, 45), "b": (70, 29, 48, 45), "c": (127, 29, 48, 45)},
    "Figure_2": {"a": (13, 91, 48, 44), "b": (70, 91, 48, 44), "c": (127, 91, 48, 44),
                 "d": (13, 23, 48, 44), "e": (70, 23, 48, 44), "f": (127, 23, 48, 44)},
    "Figure_3": {"a": (17, 24, 67, 49), "b": (109, 24, 67, 49)},
    "Figure_4": {"a": (12, 48, 50, 48), "b": (88, 69, 87, 26), "c": (88, 18, 87, 35)},
    "Figure_5": {"a": (22, 22, 39, 50), "b": (80, 22, 39, 50), "c": (138, 22, 39, 50)},
    "Figure_6": {"a": (10, 74, 87, 29), "b": (128, 74, 48, 29),
                 "c": (34, 17, 65, 39), "d": (115, 17, 61, 39)},
    "Extended_Data_1": {"a": (12, 73, 36, 35), "b": (55, 73, 36, 35),
                        "c": (98, 73, 36, 35), "d": (141, 73, 36, 35),
                        "e": (17, 16, 67, 28), "f": (108, 16, 67, 28)},
    "Extended_Data_2": {"a": (17, 87, 67, 35), "b": (108, 87, 67, 35),
                        "c": (17, 17, 67, 37), "d": (108, 17, 67, 37)},
    "Extended_Data_3": {"a": (34, 17, 56, 51), "b": (115, 17, 56, 51)},
    "Extended_Data_4": {"a": (17, 65, 67, 40), "b": (106, 65, 67, 40)},
    "Extended_Data_5": {"a": (31, 62, 55, 34), "b": (109, 62, 66, 34)},
    "Extended_Data_6": {"a": (16, 58, 67, 39), "b": (107, 58, 67, 39),
                        "c": (30, 11, 53, 28), "d": (121, 11, 53, 28)},
    "Figure_A": {"a": (18, 22, 65, 59), "b": (111, 22, 65, 59)},
    "Figure_B": {"a": (19, 86, 66, 33), "b": (110, 86, 66, 33),
                 "c": (19, 16, 66, 44), "d": (110, 16, 66, 44)},
    "Figure_C": {"a": (15, 26, 40, 51), "b": (76, 26, 40, 51), "c": (137, 26, 40, 51)},
    "Figure_D": {"a": (17, 21, 41, 58), "b": (77, 21, 41, 58), "c": (137, 21, 41, 58)},
    "Figure_E": {"a": (24, 20, 60, 66), "b": (114, 20, 60, 66)},
}


def load(name, path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def set_rect(ax, rect, height):
    x, y, width, depth = rect
    ax.set_position((x / 183, y / height, width / 183, depth / height))


def redraw_map_labels(fig, ax, longitude_gap):
    for artist in ax.get_children():
        if isinstance(artist, FeatureArtist):
            artist.set_rasterized(True)
    grid = next((child for child in ax.get_children() if isinstance(child, Gridliner)), None)
    if grid is None:
        return
    fig.canvas.draw()
    hull = ax.get_position()
    to_figure = fig.transFigure.inverted()
    xlabels, ylabels = list(grid.bottom_label_artists), list(grid.left_label_artists)
    for label in xlabels:
        if label.get_visible():
            x, _ = to_figure.transform(label.get_transform().transform(label.get_position()))
            fig.text(x, hull.y0 - longitude_gap / (72 * fig.get_figheight()), label.get_text(),
                     size=5.4, ha="center", va="top")
    for label in ylabels:
        if label.get_visible():
            _, y = to_figure.transform(label.get_transform().transform(label.get_position()))
            fig.text(hull.x0 - 6.3 / (72 * fig.get_figwidth()), y, label.get_text(),
                     size=5.4, ha="right", va="center")
    grid.bottom_labels = grid.left_labels = False
    for lines in (*grid.xline_artists, *grid.yline_artists):
        lines.set_rasterized(True)


def modifications(name, fig, panels, base):
    if name == "Figure_1":
        ax = panels["a"]
        for obj in ax.collections:
            if isinstance(obj, QuadContourSet):
                obj.set_rasterized(True)
        for label in ax.texts:
            if re.fullmatch(r"(50|80)( m)?", label.get_text()):
                label.set_visible(False)
            elif label.get_text() == "150 km":
                label.set_transform(ax.transAxes)
                label.set_position((.20, -.28))
            elif label.get_text() in {"A", "A′"}:
                x, y = label.get_position()
                label.set_position((x, y + .32))
            elif label.get_text() in {"Bohai Sea", "Yellow Sea"}:
                x, y = label.get_position()
                label.set_position((x, y + (.2 if label.get_text() == "Bohai Sea" else -.65)))
        for artist in panels["c"].artists:
            if isinstance(artist, QuiverKey):
                artist.X, artist.Y = .91, -.17
        base.note(fig, 16, 3.1, "Bathymetric contours at 20, 50 and 80 m.")
    if name == "Figure_2":
        for axis, bottom in zip([ax for ax in fig.axes if ax not in panels.values()], [80, 10, 10]):
            x, _, width, _ = axis.get_position().bounds
            set_rect(axis, (x*183, bottom, width*183, 2), 149)
    if name == "Figure_4":
        for label in panels["c"].texts:
            if label.get_text() == "+0.665":
                label.set_position((.53, .72))
    if name == "Figure_5":
        for text in fig.texts:
            if "paths" in text.get_text():
                text.set_y(83 / 88)
    if name == "Figure_6":
        world = panels["a"]
        names = [label.get_text() for label in world.texts if isinstance(label, Annotation)]
        for label in list(world.texts):
            if isinstance(label, Annotation):
                label.remove()
        for point, color, marker in zip([child for child in world.collections if not isinstance(child, FeatureArtist)],
                                         [base.BLUE, base.ORANGE, base.TEAL], ["o", "D", "^"]):
            point.set_facecolor(color)
            marker_style = MarkerStyle(marker)
            point.set_paths([marker_style.get_path().transformed(marker_style.get_transform())])
        world.legend([base.dotstyle(c, m) for c, m in zip([base.BLUE, base.ORANGE, base.TEAL], "oD^")],
                     names, loc="upper center", bbox_to_anchor=(.5, -.05), ncol=3,
                     handlelength=1, columnspacing=.85, borderaxespad=0)
    if name == "Extended_Data_2":
        for panel in "cd":
            ax = panels[panel]
            handles, labels = ax.get_legend_handles_labels()
            ax.get_legend().remove()
            fig.legend(handles, labels, loc="center left",
                       bbox_to_anchor=(ax.get_position().x0, 6.1 / 136),
                       borderaxespad=0, handlelength=1.5, fontsize=5.4, ncol=1)
    if name == "Extended_Data_6":
        for axis in (panels["c"], panels["d"]):
            axis.set_xlabel("Interval score (°C; lower is better)")
        for text in fig.texts:
            if text.get_text().startswith("Filled, cold"):
                text.set_position((.35, 107 / 111))
    if name == "Figure_C":
        panels["a"].set_xlim(0, 1.01)
        panels["a"].legend(loc="upper left", bbox_to_anchor=(0, -.30), ncol=2,
                           fontsize=5.5, handlelength=1.5, borderaxespad=0)
        panels["c"].legend(loc="upper left", bbox_to_anchor=(0, -.30), ncol=2,
                           fontsize=5.5, handlelength=1.5, borderaxespad=0)
        for text in fig.texts:
            if text.get_text().startswith("12,000 draws"):
                text.set_position((.37, .046))
    if name == "Figure_E":
        for x in panels.values():
            x.set_xlabel("Ridge − ExtraTrees MSE (°C²)")


def layout(name, fig, base):
    height = fig.get_figheight() * 25.4
    captions = {}
    texts = list(fig.texts)
    for i, text in enumerate(texts):
        label = text.get_text()
        if re.fullmatch("[a-z]", label) and text.get_weight() == "bold":
            next_text = texts[i + 1]
            captions[label] = next_text.get_text()
            text.remove()
            next_text.remove()
    axes = [axis for axis in fig.axes if not hasattr(axis, "_colorbar")]
    ids = ORDER.get(name, "".join(chr(97 + i) for i in range(len(axes))))
    panels = dict(zip(ids, axes, strict=True))
    if name in SHORT:
        captions.update(zip("abcdef", SHORT[name]))
    for label, ax in panels.items():
        if label in RECTS.get(name, {}):
            set_rect(ax, RECTS[name][label], height)
        ax.tick_params(pad=2.8)
    # Shared scalebars do not enter the data-panel comparison.
    for ax in fig.axes:
        if ax not in axes:
            ax.tick_params(pad=2.6)
    modifications(name, fig, panels, base)
    fig.canvas.draw()
    for label, ax in panels.items():
        if isinstance(ax, GeoAxes):
            redraw_map_labels(fig, ax, longitude_gap=10.4 if name == "Figure_1" else 7.9)
        height_pt = ax.get_position().height * fig.get_figheight() * 72
        width_pt = ax.get_position().width * fig.get_figwidth() * 72
        label_y = 1 + 10 / height_pt
        ax.text(0, label_y, label, transform=ax.transAxes, weight="bold", size=8,
                va="center", clip_on=False)
        ax.text(12 / width_pt, label_y, captions[label], transform=ax.transAxes,
                size=6.6, weight="normal", va="center", clip_on=False)
    for artist in fig.findobj(Text):
        if artist.get_text() and artist.get_fontsize() < 5.2:
            artist.set_fontsize(5.2)
    return panels


def render(args):
    base = load("phase8_baseline", BASE)
    new = load("phase8_evidence", NEW)
    base.setup(args.font_dir)
    base.LAND_SHELF = base.cached_land("land_shelf_10m.geojson")
    base.LAND_WORLD = base.cached_land("land_world_110m.geojson")
    plt.rcParams.update({"axes.linewidth": .64, "axes.labelpad": 2.8,
                         "svg.hashsalt": "phase08-nature", "savefig.transparent": False})
    args.output.mkdir(parents=True, exist_ok=True)
    args.qa.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1797465600")
    catalog = base.FIGURES | new.FIGURES
    blocked = False
    for name in args.figure or catalog:
        fig = catalog[name]()
        panels = layout(name, fig, base)
        alignment = require_matplotlib_panel_alignment(
            fig, json_out=args.qa / (name + ".alignment.json"), axes=list(panels.values()),
            panel_ids=list(panels), row_groups=[list(row) for row in ROWS[name]],
            column_groups=[list(col) for col in COLUMNS.get(name, ())],
            require_panel_labels=True, strict=True)
        for ext in ("pdf", "svg", "png"):
            path = args.output / f"{name}.{ext}"
            fig.savefig(path, dpi=500)
            if ext == "svg":
                path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
        plt.close(fig)
        collision = audit_pdf(args.output / f"{name}.pdf")
        (args.qa / f"{name}.collision.json").write_text(json.dumps(collision, indent=2) + "\n")
        print(name, alignment["verdict"], collision["verdict"], collision["summary"], flush=True)
        blocked |= collision["summary"]["fail"] > 0
    return 1 if blocked else 0


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--font-dir", type=Path, required=True)
    cli.add_argument("--output", type=Path, default=PHASE / "figures")
    cli.add_argument("--qa", type=Path, default=PHASE / "figure_qa")
    cli.add_argument("--figure", action="append")
    raise SystemExit(render(cli.parse_args()))
