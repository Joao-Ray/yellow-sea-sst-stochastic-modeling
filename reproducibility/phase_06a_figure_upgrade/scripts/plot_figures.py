"""Render publication plates at 183 mm from the committed source data."""
import argparse
import json
import os
from pathlib import Path
import sys

import cartopy.crs as ccrs
import cmocean
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator, PercentFormatter
import numpy as np
import pandas as pd
from pyproj import Geod
from scipy.stats import norm
from shapely.geometry import shape

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parents[1]
DATA = PHASE / "source_data"
sys.path.insert(0, str(ROOT))
from src.statistics.partial_identification import lens

WIDTH = 183
INK = "#202329"
GRAY = "#6c727a"
FAINT = "#d5d9dc"
BLUE = "#00689e"
ORANGE = "#af541c"
TEAL = "#16796f"
PURPLE = "#6f4a8e"
SEA = "#e1e7ed"
LAND = "#dfdbd1"
PC = ccrs.PlateCarree()
SHELF = ccrs.LambertConformal(central_longitude=122, central_latitude=37,
                               standard_parallels=(33, 41))
EXTENT = [117.2, 126.4, 33.2, 40.7]
GEOD = Geod(ellps="WGS84")
DIVERGE = cmocean.cm.balance
STYLE = [
    (BLUE, "o", "-"), (ORANGE, "s", "--"), (TEAL, "^", "-."),
    (PURPLE, "D", ":"), (INK, "P", "-"), (GRAY, "v", "--"),
]


def setup(font_dir):
    if font_dir:
        for path in sorted(font_dir.glob("*.ttf")):
            font_manager.fontManager.addfont(path)
    # Fail early rather than silently substituting a font in submission artwork.
    font_manager.findfont("Arial", fallback_to_default=False)
    plt.rcParams.update({
        "font.family": "Arial", "font.size": 6.5, "axes.titlesize": 7,
        "axes.labelsize": 6.5, "axes.linewidth": 0.55, "axes.edgecolor": INK,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.labelsize": 6, "ytick.labelsize": 6, "xtick.major.width": 0.5,
        "ytick.major.width": 0.5, "xtick.major.size": 2.4, "ytick.major.size": 2.4,
        "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "legend.fontsize": 6, "legend.frameon": False, "lines.linewidth": 0.9,
        "svg.fonttype": "none", "svg.hashsalt": "phase06a", "pdf.fonttype": 42,
        "savefig.facecolor": "white", "mathtext.default": "regular",
    })


def table(name):
    return pd.read_csv(DATA / f"{name}.csv")


def array(name):
    with np.load(DATA / f"{name}.npz", allow_pickle=False) as z:
        return dict(z)


def cached_land(filename):
    collection = json.loads((DATA / filename).read_text())
    return [shape(f["geometry"]) for f in collection["features"]]


def plate(height):
    return plt.figure(figsize=(WIDTH / 25.4, height / 25.4), facecolor="white")


def axis(fig, left, bottom, width, height, projection=None):
    return fig.add_axes([left / WIDTH, bottom / (fig.get_figheight() * 25.4),
                         width / WIDTH, height / (fig.get_figheight() * 25.4)],
                        projection=projection)


def caption_at(fig, left, top, label, title):
    y = top / (fig.get_figheight() * 25.4)
    fig.text(left / WIDTH, y, label, weight="bold", size=8, va="center")
    fig.text((left + 5) / WIDTH, y, title, size=7, va="center")


def map_axis(fig, left, bottom, width, height, label, title, *, left_labels=True, bottom_labels=True):
    ax = axis(fig, left, bottom, width, height, SHELF)
    ax.set_extent(EXTENT, crs=PC)
    ax.set_facecolor(SEA)
    ax.spines["geo"].set_linewidth(.55)
    ax.add_geometries(LAND_SHELF, PC, facecolor=LAND, edgecolor="#77746a", linewidth=.28, zorder=4)
    grid = ax.gridlines(draw_labels=True, xlocs=[118, 121, 124], ylocs=[34, 37, 40],
                        linewidth=.33, color="#53616b", alpha=.36, zorder=3,
                        x_inline=False, y_inline=False, rotate_labels=False)
    grid.top_labels = grid.right_labels = False
    grid.left_labels, grid.bottom_labels = left_labels, bottom_labels
    grid.xlabel_style = grid.ylabel_style = {"size": 5.4}
    grid.xpadding = grid.ypadding = 2
    caption_at(fig, left - 2, bottom + height + 3.3, label, title)
    return ax


def field(ax, data, k, cmap, limits, *, rasterized=True):
    x, y, v = (data[f"{k}_{name}"] for name in ("x", "y", "value"))
    return ax.pcolormesh(x, y, np.ma.masked_invalid(v), shading="nearest",
                         transform=PC, cmap=cmap, vmin=limits[0], vmax=limits[1],
                         rasterized=rasterized, zorder=1)


def bar(fig, mappable, left, bottom, width, label, ticks, extend="neither"):
    cax = axis(fig, left, bottom, width, 2)
    cb = fig.colorbar(mappable, cax=cax, orientation="horizontal", ticks=ticks, extend=extend)
    cb.ax.tick_params(pad=1, length=1.7)
    cb.set_label(label, labelpad=1)
    cb.outline.set_linewidth(.45)
    return cb


def note(fig, left, y, message, **kwargs):
    fig.text(left / WIDTH, y / (fig.get_figheight() * 25.4), message,
             size=6, va="center", **kwargs)


def interval(ax, x, y, lo, hi, color, marker="o", *, vertical=False, fill=True):
    ends = [[max(0, x - lo)], [max(0, hi - x)]]
    args = dict(fmt=marker, color=color, ms=3.8, lw=.8, elinewidth=.75, capsize=1.4,
                markerfacecolor=color if fill else "white", markeredgewidth=.75)
    if vertical:
        return ax.errorbar(y, x, yerr=ends, **args)
    return ax.errorbar(x, y, xerr=ends, **args)


def zero(ax, orientation="vertical"):
    line = ax.axvline if orientation == "vertical" else ax.axhline
    line(0, color=GRAY, lw=.6, ls=(0, (3, 2)), zorder=0)


def key(fig, handles, labels, *, y, columns, x=.5):
    return fig.legend(handles, labels, loc="center", ncol=columns,
                      bbox_to_anchor=(x, y / (fig.get_figheight() * 25.4)),
                      handlelength=2.2, columnspacing=1.4, handletextpad=.5)


def dotstyle(color, marker, line="none"):
    return Line2D([], [], color=color, marker=marker, linestyle=line, ms=3.8)


def scale_bar(ax, lon, lat, km):
    lon2, lat2, _ = GEOD.fwd(lon, lat, 90, km * 1000)
    ax.plot([lon, lon2], [lat, lat2], color=INK, lw=1.1, transform=ccrs.Geodetic(), zorder=8)
    for x, y in [(lon, lat), (lon2, lat2)]:
        ax.plot([x, x], [y - .05, y + .05], color=INK, lw=.75, transform=PC, zorder=8)
    ax.text((lon + lon2) / 2, (lat + lat2) / 2 + .15, f"{km} km",
            ha="center", fontsize=5.6, transform=PC, zorder=8)


def shelf_context():
    f = plate(81)
    q = array("shelf_context")
    maps = [map_axis(f, x, 20, 49, 51, p, t, left_labels=i == 0)
            for i, (x, p, t) in enumerate(zip([11, 67, 123], "abc", [
                "Shelf bathymetry", "Foundation SST, 15 Aug 2024", "Surface flow, Aug 2024"]))]
    a, b, c = maps
    depth = field(a, q, 1, cmocean.cm.deep, (0, 110), rasterized=True)
    contour = a.contour(q["1_x"], q["1_y"], q["1_value"], [20, 50, 80],
                        transform=PC, zorder=2, colors="#eef2f4", linewidths=.35)
    a.clabel(contour, levels=[50, 80], inline=True, fmt="%d m", fontsize=5, colors=INK)
    for text, x, y in [("Bohai Sea", 119.53, 39.34), ("Yellow Sea", 123.05, 35.15)]:
        a.text(x, y, text, transform=PC, ha="center", va="center", fontsize=6.2, zorder=8,
               bbox=dict(facecolor="white", edgecolor="none", alpha=.86, pad=1.1))
    section = table("glorys_section")
    x, y = section.lon, section.lat.iloc[0]
    a.plot([x.min(), x.max()], [y, y], transform=PC, color="#171717", lw=1, zorder=7)
    for lx, name in [(x.min(), "A"), (x.max(), "A′")]:
        a.text(lx, y + .15, name, transform=PC, weight="bold", ha="center", zorder=8,
               bbox=dict(facecolor="white", edgecolor="none", alpha=.85, pad=.45))
    # The dotted bounds show the coordinate rectangle of the archived grid.
    support = array("archived_forecasts")
    x, y = support["0_x"], support["0_y"]
    a.add_patch(Rectangle((x.min(), y.min()), np.ptp(x), np.ptp(y), fill=False,
                          edgecolor=INK, linewidth=.65, linestyle=":", transform=PC, zorder=6))
    scale_bar(a, 118.05, 33.65, 150)
    sst = field(b, q, 0, cmocean.cm.thermal, (16, 32), rasterized=True)
    speed = field(c, q, 2, cmocean.cm.speed, (0, .45))
    vx, vy, u, v = [q[f"2_{k}"][::2, ::2] for k in ("vector_x", "vector_y", "u", "v")]
    arrows = c.quiver(vx, vy, u, v, transform=PC, scale=1.6, width=.005,
                      color="#252425", pivot="middle", zorder=5)
    c.quiverkey(arrows, .72, .94, .25, "0.25 m/s", labelpos="N",
                labelsep=.035, fontproperties={"size": 5.5})
    bar(f, depth, 15, 13, 39, "ETOPO1 depth (m)", [0, 25, 50, 75, 100], "max")
    bar(f, sst, 71, 13, 39, "OSTIA SST (°C)", [16, 20, 24, 28, 32], "both")
    bar(f, speed, 127, 13, 39, "GLORYS12 speed (m/s)", [0, .15, .30, .45], "max")
    return f


def sst_products():
    f = plate(149)
    paired, archived = array("matched_sst"), array("archived_forecasts")
    titles = ["OISST", "Nighttime AMSR2", "OSTIA on common grid",
              "EOF–AR error", "ExtraTrees error", "AMSR2 minus OISST contrast"]
    axs = [map_axis(f, [11, 67, 123][i % 3], [88, 16][i // 3], 49, 48,
                   chr(97 + i), title, left_labels=i % 3 == 0)
           for i, title in enumerate(titles)]
    for i in range(3):
        m = field(axs[i], paired, i, cmocean.cm.thermal, (7, 24))
    for i in [0, 1]:
        e = field(axs[3 + i], archived, 4 + i, DIVERGE, (-4, 4))
    shift = field(axs[5], paired, 5, DIVERGE, (-1.6, 1.6))
    bar(f, m, 55, 80, 71, "Common-night mean SST (°C)", [8, 12, 16, 20, 24], "both")
    bar(f, e, 27, 9, 70, "15 Aug 2024 forecast minus OISST (°C)", [-4, -2, 0, 2, 4], "both")
    bar(f, shift, 128, 9, 38, "Mean change in MSE contrast (°C²)", [-1.6, -.8, 0, .8, 1.6], "both")
    return f


def identifiability():
    f = plate(88)
    z = table("empirical_diagram").query("region == 'Yellow–Bohai'").set_index("group")
    a = axis(f, 17, 24, 70, 49)
    b = axis(f, 108, 24, 68, 49)
    caption_at(f, 7, 80, "a", "Sharp two-product bounds")
    caption_at(f, 97, 80, "b", "Seasonal sensitivity at r/R = 0.55")
    a.axvspan(.46, .5, color="#e7e9ec", zorder=0)
    a.text(.478, 1.47, "Incompatible", rotation=90, ha="center", va="top", size=5.5, color=GRAY)
    zero(a, "horizontal")
    a.axvline(.55, color=GRAY, ls=":", lw=.65)
    for group, (color, marker, ls) in zip(["all", "DJF", "JJA"], STYLE):
        row = z.loc[group]
        ratios = np.linspace(.5, .72, 160)
        signal = np.array([lens(row.D0, row.D1, row.G, row.R, r * row.R, r * row.R) for r in ratios])
        if group == "all":
            includes_tie = (signal[:, 0] <= 0) & (signal[:, 1] >= 0)
            a.fill_between(ratios, signal[:, 0], signal[:, 1], where=includes_tie,
                           color="#e5f0f4", zorder=-1)
        a.plot(ratios, signal[:, 0], color=color, ls=ls)
        a.plot(ratios, signal[:, 1], color=color, ls=ls)
        a.plot(row.r_tie_ratio, 0, color=color, marker=marker, ms=3.6)
    a.set(xlim=(.46, .72), ylim=(-1.7, 1.7), xlabel="Assumed common radius / product RMS gap (r/R)",
          ylabel="EOF–AR minus ExtraTrees MSE (°C²)")
    zero(b)
    seasons = ["DJF", "MAM", "JJA", "SON"]
    for y, name in enumerate(seasons):
        r = z.loc[name]
        b.plot([r.outer_lo, r.outer_hi], [y, y], color="#8c98a4", lw=1.0)
        b.plot([r.sample_lo, r.sample_hi], [y, y], color=BLUE, lw=2.6, solid_capstyle="butt")
    b.set(yticks=range(4), yticklabels=[f"{s} ({z.loc[s, 'n']} d)" for s in seasons],
          ylim=(3.65, -.65), xlim=(-2.4, 2.8), xlabel="EOF–AR minus ExtraTrees MSE (°C²)")
    key(f, [dotstyle(c, m, ls) for c, m, ls in STYLE[:3]], ["Pooled", "DJF", "JJA"], y=12, columns=3, x=.29)
    note(f, 97, 12, "Blue, sharp sample bounds   Grey, sampling-aware outer interval")
    return f


def observation_gate():
    f = plate(112)
    support = array("night_support")
    ax = map_axis(f, 11, 45, 51, 54, "a", "Accepted nighttime retrievals")
    im = field(ax, support, 0, cmocean.cm.amp, (0, .75))
    bar(f, im, 17, 34, 38, "Fraction of calendar dates", [0, .25, .5, .75])
    argo = table("argo_context").query("plotted")
    ax.scatter(argo.lon, argo.lat, s=9, marker="o", facecolor="white", edgecolor=INK,
               linewidth=.52, transform=PC, zorder=7)
    f.text(.065, .16, "288 of 651 sea cells had zero accepted nights\n(43.72% of fixed study-area weight).", size=6.2)
    f.text(.065, .097, "Open circles, public Argo profile positions\n(17 profiles; context only).", size=6.2)
    g = table("anchor_holdouts")
    h = table("anchor_gates").query("split=='hold'").merge(
        table("anchor_gates").query("split=='cal'")[["km", "h", "upperO", "upperA"]],
        on=["km", "h"], suffixes=("", "_cal"))
    a = axis(f, 89, 69, 86, 26)
    b = axis(f, 89, 18, 86, 35)
    caption_at(f, 73, 102, "b", "Joint platform and year holdout · nine matchup windows")
    caption_at(f, 73, 59, "c", "Original and one-axis holdouts · 20 km / 3 h")
    strict_window, = np.flatnonzero(h.km.eq(20) & h.h.eq(3))
    a.axhspan(strict_window-.4, strict_window+.4, color="#e9edf0", zorder=-1)
    for y, r in enumerate(h.itertuples()):
        start = r.upperO_cal + r.upperA_cal
        a.plot([start, r.R], [y, y], color="#9b9fa5", lw=.7)
        a.plot(start, y, "o", color=BLUE, ms=3)
        a.plot(r.R, y, "D", color=ORANGE, ms=3)
    h_labels = [f"{r.km} km / {r.h:g} h" for r in h.itertuples()]
    a.set(yticks=range(len(h)), yticklabels=h_labels, ylim=(8.6, -.6), xlim=(1.8, 3.65),
          xlabel="RMS scale (°C)")
    typ = [
        ("Joint", g.fold.eq("original")), ("Year", g.fold.str.startswith("year")),
        ("Season", g.fold.str.startswith("season")), ("Latitude", g.fold.str.startswith("band")),
        ("Platform type", g.fold.str.startswith("platform_type")),
        ("Platform fold", g.fold.str.startswith("platform_fold")),
    ]
    zero(b)
    for y, (_, mask) in enumerate(typ):
        q = g.loc[mask]
        off = np.linspace(-.17, .17, len(q)) if len(q) > 1 else [0]
        b.scatter(q.excess, y + np.asarray(off), s=10, marker="D" if y == 0 else "o",
                  color=ORANGE if y == 0 else BLUE, zorder=3)
    b.set(yticks=range(len(typ)), yticklabels=[x[0] for x in typ], ylim=(5.65, -.7),
          xlim=(-2.35, .93), xlabel="Product RMS minus sum of calibrated limits (°C)")
    b.text(.645, -.3, "+0.665", color=ORANGE, ha="right", va="bottom")
    key(f, [dotstyle(BLUE, "o"), dotstyle(ORANGE, "D")],
        ["Sum of calibrated limits (b)", "Held product RMS (b)"], y=6, columns=2)
    return f


def wilson(rate, n):
    z = norm.ppf(.975)
    center = (rate + z*z/(2*n)) / (1 + z*z/n)
    radius = z * np.sqrt(rate * (1 - rate) / n + z*z / (4*n*n)) / (1 + z*z/n)
    return center - radius, center + radius


def decision_risk():
    f = plate(88)
    a, b, c = [axis(f, x, 21, width, 50) for x, width in [(18, 45), (74, 48), (133, 44)]]
    caption_at(f, 6, 78, "a", "False declarations at a true tie")
    caption_at(f, 70, 78, "b", "Correct declarations")
    caption_at(f, 131, 78, "c", "95% interval coverage")
    z = table("calibrated_risk")
    methods = ["constant-width", "HAC59", "fixed-b146"]
    scenarios = list(z.scenario.unique())
    for j, (method, (color, marker, ls)) in enumerate(zip(methods, STYLE)):
        for i, scenario in enumerate(scenarios):
            r = z.query("scenario == @scenario and method == @method and true_contrast == 0").iloc[0]
            interval(a, r.wrong, i + (j - 1)*.18, r.wrong_lo, r.wrong_hi, color, marker)
        q = z.query("scenario == 'in-model' and method == @method").sort_values("true_contrast")
        b.plot(q.true_contrast, q.correct, color=color, ls=ls)
        for r in q.itertuples():
            interval(b, r.correct, r.true_contrast, *wilson(r.correct, r.paths), color, marker, vertical=True)
    a.axvline(.05, color=GRAY, lw=.65, ls=":")
    a.set(yticks=range(3), yticklabels=["Matched", "Higher AR", "Shared bias"],
          ylim=(2.5, -.5), xlim=(0, .19), xlabel="False declaration rate")
    a.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    note(f, 18, 74, "10,000 test paths / condition")
    note(f, 133, 74, "720 paths / method")
    b.set(xlabel="True MSE contrast (°C²)", ylabel="Correct declaration rate", ylim=(0, .22),
          xticks=[-.3, -.1, .1, .3])
    b.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    inf = table("inference").query("D == 0 and scenario == 'persistent'")
    chosen = ["HAC", "stationary", "time_space_blocks", "fixed_b_reference"]
    for y, method in enumerate(chosen):
        r = inf.loc[inf.method.eq(method)].iloc[0]
        interval(c, r.coverage, y, *wilson(r.coverage, r.replicates), INK)
    c.axvline(.95, color=GRAY, lw=.65, ls=":")
    c.set(yticks=range(4), yticklabels=["HAC", "Stationary", "Time–space", "Fixed b"], ylim=(3.5, -.5),
          xlim=(.74, 1.01), xlabel="Coverage under persistent null")
    c.tick_params(axis="y", labelsize=5.4)
    c.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    key(f, [dotstyle(*s) for s in STYLE[:3]], ["Constant width", "HAC (59 lags)", "Fixed b (146 lags)"],
        y=8, columns=3)
    return f


def geographic_transfer():
    f = plate(114)
    world = axis(f, 12, 66, 87, 37, ccrs.EqualEarth(central_longitude=15))
    world.set_global()
    world.set_facecolor(SEA)
    world.add_geometries(LAND_WORLD, PC, facecolor=LAND, edgecolor="#a6a196", linewidth=.18)
    world.spines["geo"].set_linewidth(.45)
    caption_at(f, 7, 108, "a", "Source shelf and geographic holdouts")
    geography = [("Yellow–Bohai", 122, 37, BLUE, (79, 101)), ("Kuroshio", 149.75, 35.75, ORANGE, (91, 92)),
                 ("Mediterranean", 15, 35, ORANGE, (31, 102))]
    for name, lon, lat, color, (x, y) in geography:
        world.scatter(lon, lat, color=color, s=13, marker="o" if color==BLUE else "D",
                      transform=PC, zorder=5, edgecolor="white", linewidth=.4)
        target = world.projection.transform_point(lon, lat, PC)
        world.annotate(name, target, xycoords=world.transData, xytext=(x / WIDTH, y / 114),
                       textcoords=f.transFigure, fontsize=5.7, ha="center",
                       arrowprops={"arrowstyle": "-", "lw": .45, "color": GRAY})
    a = axis(f, 33, 17, 67, 39)
    b = axis(f, 132, 17, 43, 39)
    c = axis(f, 129, 71, 46, 28)
    caption_at(f, 108, 108, "b", "Mediterranean · standardized")
    caption_at(f, 7, 62, "c", "Forecast contrast by tile and product")
    caption_at(f, 111, 62, "d", "Paired change")
    z = table("paired_product").query("block_days == 60").set_index(["region", "mode"])
    labels = []
    for i, (region, mode) in enumerate([(r, m) for r in ["Kuroshio", "Mediterranean"] for m in ["direct", "scaled", "local"]]):
        q = z.loc[(region, mode)]
        labels.append(f"{'Kuroshio' if region == 'Kuroshio' else 'Med.'} · {mode}")
        interval(a, q.oisst, i - .13, q.oisst_lo, q.oisst_hi, BLUE)
        interval(a, q.ostia, i + .13, q.ostia_lo, q.ostia_hi, ORANGE, "D")
        interval(b, q.ostia_minus_oisst, i, q.paired_lo, q.paired_hi, INK, "s")
    for ax in [a, b]:
        zero(ax)
        ax.axhline(2.5, color=FAINT, lw=.55)
        ax.set(ylim=(5.55, -.55), yticks=range(6))
    a.set(yticklabels=labels, xlim=(-3.9, .8), xlabel="Ridge minus ExtraTrees MSE (°C²)")
    b.set(yticklabels=[], xlim=(-.95, .20), xlabel="OSTIA minus OISST (°C²)")
    q = z.loc[("Mediterranean", "scaled")]
    for y, prefix, color, marker in [(0, "oisst", BLUE, "o"), (1, "ostia", ORANGE, "D")]:
        interval(c, q[prefix], y, q[f"{prefix}_lo"], q[f"{prefix}_hi"], color, marker)
    interval(c, q.ostia_minus_oisst, 2, q.paired_lo, q.paired_hi, INK, "s")
    zero(c)
    c.set(yticks=[0, 1, 2], yticklabels=["OISST", "OSTIA", "Change"], ylim=(2.55, -.55),
          xlim=(-.33, .32), xlabel="Contrast or paired change (°C²)")
    key(f, [dotstyle(BLUE, "o"), dotstyle(ORANGE, "D"), dotstyle(INK, "s")],
        ["OISST", "OSTIA", "Paired product change · pointwise 95% intervals"], y=5, columns=3)
    return f


def seasonal_state():
    f = plate(120)
    z = array("monthly_spatial")
    # Quarter-spaced months from the existing calendar climatology, selected
    # before rendering this layout to make the seasonal comparison systematic.
    for i, (month, name) in enumerate(zip([1, 4, 7, 10], ["February", "May", "August", "November"])):
        a = map_axis(f, 10 + 43*i, 69, 39, 39, chr(97+i), name, left_labels=i == 0)
        common = field(a, z, month, DIVERGE, (-3, 3))
        a.contour(z[f"{month}_x"], z[f"{month}_y"], z[f"{month}_contrast"], [0],
                  colors=[INK], linewidths=.54, transform=PC, zorder=5)
    bar(f, common, 54, 62, 72, "OISST anomaly (°C); black, zero forecast MSE contrast", [-3, -1.5, 0, 1.5, 3], "both")
    a = axis(f, 14, 16, 70, 27)
    b = axis(f, 109, 16, 65, 27)
    caption_at(f, 6, 49, "e", "Area with lower ExtraTrees MSE")
    caption_at(f, 96, 49, "f", "2025 product-switch diagnostics")
    frac = table("monthly_sign_fraction")
    a.plot(frac.month, frac.tree_lower_area_fraction, "-o", color=TEAL, ms=2.8)
    a.axhline(.5, color=GRAY, ls=":", lw=.65)
    a.set(ylim=(0, 1), xlim=(.7, 12.3), ylabel="Fraction of fixed sea area",
          xticks=range(1, 13), xticklabels=list("JFMAMJJASOND"))
    a.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    q = table("state_prediction")
    for j, (method, s) in enumerate(zip(q.method.unique(), STYLE)):
        r = q.query("method == @method")
        b.scatter(r.daily_rmse, np.arange(4) + (j - 1)*.19, marker=s[1], color=s[0], s=15)
    for i, (_, r) in enumerate(q.query("method == 'calendar_position'").iterrows()):
        b.text(1.68, i, f"{r.days} d", va="center", ha="right", size=5.5)
    b.set(xlim=(1.0, 1.70), ylim=(3.6, -.6), yticks=range(4), xlabel="Daily shift RMSE (°C²)",
          yticklabels=["Whole shelf", "Bohai", "North", "South"])
    key(f, [dotstyle(c, m) for c, m, _ in STYLE[:3]],
        ["Calendar + location", "+ Ocean state", "+ Realized support and forecast gap"], y=5, columns=3)
    return f


def vertical_and_heat():
    f = plate(136)
    z = table("heat_budget").query("group == 'all'")
    dates = pd.to_datetime(z.month + "-01")
    a, b = [axis(f, x, 16, 69, 42) for x in [16, 106]]
    caption_at(f, 7, 65, "c", "Mixed-layer tendency proxies")
    caption_at(f, 97, 65, "d", "Unattributed difference")
    for name, label, sty in zip(["storage", "advection", "surface_flux"],
                                 ["Surface change", "Horizontal transport", "Surface forcing"], STYLE):
        a.plot(dates, z[name], label=label, color=sty[0], ls=sty[2])
    a.legend(loc="lower left", handlelength=2.6, borderpad=.25)
    b.fill_between(dates, z.proxy_min, z.proxy_max, color="#d4e4e9", label="Flux and depth sensitivity")
    b.plot(dates, z.residual_proxy, color=ORANGE, label="Unattributed difference")
    b.legend(loc="lower left", handlelength=2.6, borderpad=.25)
    for ax in [a, b]:
        zero(ax, "horizontal")
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.set(xlim=(dates.min(), dates.max()), ylim=(-.45, .45), ylabel="Temperature tendency (°C/day)")
    section = table("glorys_section")
    for left, label, (period, q) in zip([16, 106], "ab", section.groupby("month")):
        top = axis(f, left, 86, 69, 36)
        label_text = "February 2024" if period.endswith("02") else "August 2024"
        caption_at(f, left - 9, 128, label, label_text + " · GLORYS12 along A–A′")
        mat = q.pivot(index="depth_m", columns="lon", values="potential_temp_deg_c")
        temp = top.pcolormesh(mat.columns, mat.index, mat.values, cmap=cmocean.cm.thermal,
                              vmin=3, vmax=30, shading="nearest", rasterized=True)
        top.set(facecolor=LAND, xlabel="Longitude (°E)", ylabel="Model depth (m)",
                ylim=(95, 0), xticks=[120, 121, 122, 123, 124, 125])
        top.axvline(123, color="#ffffff", linewidth=.65, linestyle=":")
    bar(f, temp, 67, 75, 52, "Potential temperature (°C)", [5, 10, 15, 20, 25, 30], "both")
    return f


def extremes():
    f = plate(111)
    z = table("extreme_intervals").query("group in ['all', 'cold']")
    names = ["Fixed", "Anomaly scaled", "State quantile", "State split", "14-day maxima", "Tail fit"]
    ext = ["2025 · 3,991 cold cell-days", "Jan–Aug 2026 · 1,016 cold cell-days"]
    for year, heading, left, label in zip([2025, 2026], ext, [16, 106], "ab"):
        ax = axis(f, left, 55, 67, 42)
        caption_at(f, left-9, 103, label, heading)
        ax.axhline(.95, color=GRAY, ls=":", lw=.7)
        for method, (color, marker, _) in zip(z.method.unique(), STYLE):
            for r in z.query("year == @year and method == @method").itertuples():
                interval(ax, r.coverage, r.width, r.lo, r.hi, color, marker,
                         vertical=True, fill=r.group == "cold")
        ax.set(xlabel="Mean prediction interval width (°C)", ylabel="Empirical coverage",
               xlim=(4.8, 10.1), ylim=(.48, 1.015))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    a = axis(f, 39, 8, 52, 29)
    b = axis(f, 112, 8, 62, 29)
    caption_at(f, 7, 42, "c", "Cold-event interval score (°C; lower is better)")
    for i, (method, (color, marker, _)) in enumerate(zip(z.method.unique(), STYLE)):
        for ax, year in [(a, 2025), (b, 2026)]:
            r = z.query("year == @year and method == @method and group == 'cold'").iloc[0]
            ax.scatter(r.score, i, c=color, marker=marker, s=14, zorder=3)
    for ax, year in [(a, "2025"), (b, "Jan–Aug 2026")]:
        ax.set(ylim=(5.5, -.5), xlim=(5.5, 14.8), yticks=range(6), xlabel=year)
        dataset_year = int(year[-4:])
        reference = z.query("year == @dataset_year and method == 'fixed' and group == 'cold'")
        ax.axvline(reference.score.iloc[0], c=GRAY, ls=":", lw=.6, zorder=0)
    a.set_yticklabels(names)
    b.set_yticklabels([])
    note(f, 113, 41, "Filled, cold events   Open, all cell-days")
    return f


def latent_recovery():
    f = plate(82)
    q = table("latent_models")
    budget = table("synthetic_budget")
    a = axis(f, 34, 17, 56, 51)
    b = axis(f, 111, 17, 61, 51)
    caption_at(f, 7, 75, "a", "Coverage of known truth")
    caption_at(f, 100, 75, "b", "Compatibility and actual inclusion")
    names = ["Proxy mean", "Triple proxy", "IID Bayes", "Separable GP",
             "State space", "Correlated GP", "Anchored GP"]
    law_styles = [("independent", BLUE, "o"), ("shared", ORANGE, "s"), ("shifted", TEAL, "^")]
    for j, (law, c, marker) in enumerate(law_styles):
        g = q.query("scenario == @law")
        for i, r in enumerate(g.itertuples()):
            interval(a, r.coverage, i + (j - 1)*.19, *wilson(r.coverage, r.replicates), c, marker)
    a.axvline(.95, color=GRAY, ls=":", lw=.65)
    a.set(yticks=range(7), yticklabels=names, ylim=(6.6, -.6), xlim=(-.025, 1.03), xlabel="Coverage")
    a.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for i, (law, c, marker) in enumerate(law_styles):
        for j, r in enumerate(budget.query("scenario == @law").itertuples()):
            y = 2*i+j
            b.plot([r.compliance, r.compatibility], [y, y], color=c, lw=.75)
            b.scatter(r.compliance, y, color=c, marker=marker, s=16, zorder=3)
            b.scatter(r.compatibility, y, facecolor="white", edgecolor=c, marker=marker, s=16, zorder=3)
    b.set(yticks=range(6), yticklabels=["Matched", "Shifted"]*3, ylim=(5.65, -.65), xlim=(-.025, 1.04),
          xlabel="Filled, true inclusion   Open, compatible budgets")
    b.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    key(f, [dotstyle(c, m) for _, c, m in law_styles],
        ["Independent errors", "Shared errors", "Shared errors and drift"], y=6, columns=3)
    return f


def design_slices():
    f = plate(119)
    d = table("phase_diagram")
    for x, label, text, ar, support in [
        (18, "a", "Lower persistence · full coverage", .3, 1.),
        (103, "b", "Higher persistence · quarter coverage", .95, .25),
    ]:
        ax = axis(f, x, 62, 64, 43)
        caption_at(f, x-10, 111, label, text)
        q = d.query("length == 180 and rho == .75 and state == 'stratified' and coverage_fraction == @support and ar == @ar")
        m = q.pivot(index="sigma", columns="D", values="correct")
        x_edges = np.arange(len(m.columns) + 1) - .5
        y_edges = np.arange(len(m.index) + 1) - .5
        im = ax.pcolormesh(x_edges, y_edges, m, shading="flat", cmap=cmocean.cm.tempo,
                           vmin=0, vmax=1)
        for i, (_, r) in enumerate(m.iterrows()):
            for j, v in enumerate(r):
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", color="white" if v > .58 else INK)
        ax.set(xticks=range(len(m.columns)), xticklabels=[f"{v:g}" for v in m.columns],
               yticks=range(len(m)), yticklabels=m.index, xlabel="True population contrast (°C²)",
               ylabel="Projected noise scale (°C²)")
    cb = bar(f, im, 56, 50, 73, "Correct declarations (1,000 draws per condition)", [0, .25, .5, .75, 1])
    cb.ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax = axis(f, 20, 13, 151, 24)
    caption_at(f, 8, 42, "c", "Power under the historical long-run variance assumption")
    d = table("power")
    target_sd = 5.337
    sd, = d.loc[d.calendar_sd.eq(target_sd), "calendar_sd"].unique()
    days = np.linspace(365, 3300, 240)
    for color, marker, ls, effect in [(BLUE, "o", "-", .10), (ORANGE, "s", "--", .30), (TEAL, "^", "-.", .45)]:
        nc = effect * np.sqrt(days) / sd
        power = norm.sf(1.96 - nc) + norm.cdf(-1.96 - nc)
        ax.plot(days, power, color=color, ls=ls, label=f"{effect:.2f} °C²")
        ax.scatter([1095], [np.interp(1095, days, power)], color=color, marker=marker, s=9, zorder=3)
    ax.axhline(.8, color=GRAY, ls=":", lw=.65)
    ax.axvline(1095, color=GRAY, ls=":", lw=.65)
    ax.set(xlabel="Calendar days", ylabel="Normal-test power", ylim=(0, 1.03))
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.legend(loc="lower right", ncol=3, bbox_to_anchor=(1, 1.07), borderaxespad=0)
    return f


def network_design():
    f = plate(112)
    z = table("network")
    sites = table("network_layout")
    q = z.groupby(["law", "method"], sort=False).mean(numeric_only=True)
    a = axis(f, 32, 61, 55, 36)
    b = axis(f, 105, 61, 68, 36)
    c = axis(f, 32, 15, 141, 25)
    caption_at(f, 7, 104, "a", "Width under the design law")
    caption_at(f, 95, 104, "b", "Coverage under process shift")
    caption_at(f, 7, 47, "c", "Selected locations at equal observation cost")
    names = ["Random", "Uniform", "Front", "State", "Directional", "Two-law"]
    for i, method in enumerate(["random", "uniform", "front", "state", "uncertainty", "robust"]):
        r, s = [q.loc[(law, method)] for law in ["design", "persistent_biased"]]
        a.scatter(r.width, i, c=BLUE, s=15)
        b.plot([r.coverage, s.coverage], [i, i], c=GRAY, lw=.75)
        b.scatter(r.coverage, i, c=BLUE, s=14)
        b.scatter(s.coverage, i, c=ORANGE, marker="D", s=14, zorder=4)
    for ax, labels in [(a, names), (b, [""]*6)]:
        ax.set(ylim=(5.6, -.6), yticks=range(6), yticklabels=labels)
    a.set(xlabel="Mean 95% interval width (°C²)", xlim=(.42, 1.25))
    b.set(xlabel="Empirical coverage", xlim=(.50, 1.02))
    b.axvline(.95, color=GRAY, ls=":", lw=.65)
    b.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for i, method in enumerate(["uniform", "uncertainty", "robust"]):
        for j, (depth, color, marker) in enumerate(zip(sites.depth.unique(), [BLUE, ORANGE], ["o", "D"])):
            s = sites.query("method == @method and depth == @depth")
            c.scatter(s.km, np.full(len(s), i+(j-.5)*.25), c=color,
                      s=10+s.cost*2, marker=marker, alpha=.8, label=depth if i == 0 else None)
    c.set(yticks=range(3), yticklabels=["Uniform", "Directional", "Two-law"], ylim=(2.55, -.55),
          xlabel="Distance along synthetic array (km)")
    c.legend(loc="upper right", ncol=2, bbox_to_anchor=(1, 1.26), borderaxespad=0)
    key(f, [dotstyle(BLUE, "o"), dotstyle(ORANGE, "D")], ["Design law (b)", "Shifted law (b)"], y=52, columns=2)
    return f


FIGURES = {
    "Figure_1": shelf_context, "Figure_2": sst_products, "Figure_3": identifiability,
    "Figure_4": observation_gate, "Figure_5": decision_risk, "Figure_6": geographic_transfer,
    "Extended_Data_1": seasonal_state, "Extended_Data_2": vertical_and_heat,
    "Extended_Data_3": latent_recovery, "Extended_Data_4": design_slices,
    "Extended_Data_5": network_design, "Extended_Data_6": extremes,
}


def run(output, font_dir, names):
    global LAND_SHELF, LAND_WORLD
    setup(font_dir)
    LAND_SHELF = cached_land("land_shelf_10m.geojson")
    LAND_WORLD = cached_land("land_world_110m.geojson")
    output.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1797465600")
    for name in names:
        f = FIGURES[name]()
        for ext in ["pdf", "svg", "png"]:
            path = output / f"{name}.{ext}"
            f.savefig(path, dpi=500)
            if ext == "svg":
                path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
        plt.close(f)
        print(name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=PHASE / "figures", type=Path)
    parser.add_argument("--font-dir", type=Path)
    parser.add_argument("--figure", action="append", choices=FIGURES)
    args = parser.parse_args()
    run(args.output, args.font_dir, args.figure or FIGURES)
