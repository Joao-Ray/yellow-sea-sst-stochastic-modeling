"""Render the eight audited plates from the native grids and scored replay tables."""
from functools import lru_cache
import os
from pathlib import Path
import string
import sys

import cartopy.crs as ccrs
from cartopy.mpl.ticker import LatitudeFormatter, LongitudeFormatter
import cmocean
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt, ticker
from matplotlib.colors import ListedColormap, Normalize, PowerNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib import font_manager
import numpy as np
import pandas as pd
from pyproj import Geod
from shapely import box as geographic_box, from_geojson

HERE = Path(__file__).resolve().parents[1]
DATA, FIG = HERE / "source_data", HERE / "figures"
BASE = HERE.parent / "phase_10_integrated_manuscript"
P6 = HERE.parent / "phase_06a_figure_upgrade" / "source_data"
P7 = HERE.parent / "phase_07_robust_identifiability" / "source_data"
P9 = HERE.parent / "phase_09_optimal_observation" / "phase_09c"
PC = ccrs.PlateCarree()
NAVY, ORANGE, TEAL, GRAY, PURPLE = "#174360", "#ba4c19", "#047f76", "#62707c", "#714b90"
INK, MUTED = "#192933", "#4b5a61"
LAND, WATER = "#e7e4db", "#f5f6f4"
SHELF, NORTH = (117, 128, 31, 42), (-5, 12, 50, 61)
YTILE, NTILE = (122, 124, 35, 37), (1, 3, 55, 57)
C = cmocean.cm

for path in Path(os.environ.get("FIGURE_FONT_DIR", "/usr/local/share/fonts")).glob("*.ttf"):
    font_manager.fontManager.addfont(str(path))
FONT = "Arial" if "Arial" in {f.name for f in font_manager.fontManager.ttflist} else "Liberation Sans"
mpl.rcParams.update({
    "font.family": FONT, "font.size": 6.5, "axes.labelsize": 6.7, "axes.titlesize": 7,
    "xtick.labelsize": 6, "ytick.labelsize": 6, "legend.fontsize": 6.1,
    "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .55,
    "xtick.major.width": .5, "ytick.major.width": .5, "xtick.major.size": 2,
    "ytick.major.size": 2, "pdf.fonttype": 42, "svg.fonttype": "none",
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "savefig.facecolor": "white", "figure.dpi": 150,
})


def new(height, rows, cols, **kw):
    f = plt.figure(figsize=(183/25.4, height/25.4))
    g = f.add_gridspec(rows, cols, **({"left": .075, "right": .985, "top": .96, "bottom": .08,
                                      "hspace": .49, "wspace": .26} | kw))
    return f, g


def title(ax, letter, name, left=0, y=1.05):
    ax.set_gid(string.ascii_lowercase[letter])
    ax.text(left, y, string.ascii_lowercase[letter], fontsize=8, fontweight="bold",
            transform=ax.transAxes, va="bottom")
    ax.annotate(name, (left, y), xycoords="axes fraction", xytext=(10, 0),
                textcoords="offset points", fontsize=6.9, va="bottom", ha="left")


@lru_cache
def coast(region):
    return from_geojson((DATA / f"coast_{region}.geojson").read_text())


def geo(fig, slot, extent=SHELF, region="shelf", *, lon=False, lat=False, ticks=None):
    w, e, s, n = extent
    proj = ccrs.LambertConformal(central_longitude=(w+e)/2, central_latitude=(s+n)/2,
                                standard_parallels=(s, n), cutoff=5)
    ax = fig.add_subplot(slot, projection=proj)
    ax.set_extent(extent, crs=PC)
    ax.set_facecolor(WATER)
    crop = geographic_box(w, s, e, n)
    land = coast(region)
    ax.add_geometries([land.intersection(crop)], PC, facecolor=LAND, edgecolor="none", zorder=0.5)
    ax.add_geometries([land.boundary.intersection(crop)], PC, facecolor="none", edgecolor="#64727a",
                      linewidth=.25, zorder=4)
    ax.spines["geo"].set_linewidth(.44)
    gx, gy = ticks or ((120, 125), (34, 38))
    gl = ax.gridlines(crs=PC, draw_labels=lat or lon, xlocs=gx, ylocs=gy,
                      linewidth=.26, color="#596970", alpha=.33, linestyle=":",
                      x_inline=False, y_inline=False, zorder=5)
    gl.xformatter = LongitudeFormatter(number_format="g", degree_symbol="°")
    gl.yformatter = LatitudeFormatter(number_format="g", degree_symbol="°")
    gl.top_labels = gl.right_labels = False
    gl.left_labels = lat
    gl.bottom_labels = lon
    gl.rotate_labels = False
    gl.xlabel_style = gl.ylabel_style = {"size": 5.5, "color": MUTED}
    gl.xpadding = gl.ypadding = 2
    return ax


def edges(v):
    v = np.asarray(v, float)
    assert np.all(np.diff(v) > 0)
    return np.r_[v[0]-(v[1]-v[0])/2, (v[1:]+v[:-1])/2, v[-1]+(v[-1]-v[-2])/2]


def gridplot(ax, x, y, z, cmap, vlim):
    return ax.pcolormesh(edges(x), edges(y), np.ma.masked_invalid(z), transform=PC,
                         shading="flat", cmap=cmap, norm=Normalize(*vlim),
                         linewidth=0, edgecolor="none", antialiased=False, rasterized=True)


def cells(ax, x, y, z, cmap, vlim):
    xi, yi = np.unique(x), np.unique(y)
    arr = np.full((len(yi), len(xi)), np.nan)
    arr[np.searchsorted(yi, y), np.searchsorted(xi, x)] = z
    return gridplot(ax, xi, yi, arr, cmap, vlim)


def bar(ax, obj, label, ticks=None, width="78%", y=-.19, extend="neither"):
    # Coordinates are local to the data axes so shared bars align with equal maps.
    width = float(width.strip("%"))/100
    cax = ax.inset_axes([(1-width)/2, y, width, .042])
    cb = ax.figure.colorbar(obj, cax=cax, orientation="horizontal", ticks=ticks, extend=extend)
    cb.outline.set_linewidth(.36)
    cb.ax.tick_params(length=1.9, pad=1.2, labelsize=5.7)
    cb.set_label(label, fontsize=6.1, labelpad=.5)
    return cb


def strip(fig, obj, rect, label, ticks=None, extend="neither"):
    cb = fig.colorbar(obj, cax=fig.add_axes(rect), orientation="horizontal", ticks=ticks, extend=extend)
    cb.outline.set_linewidth(.35)
    cb.ax.tick_params(length=1.9, pad=1.2, labelsize=5.7)
    cb.set_label(label, fontsize=6.1, labelpad=.5)
    return cb


def box(ax, window, color=INK, **kw):
    w, e, s, n = window
    ax.add_patch(Rectangle((w, s), e-w, n-s, transform=PC, fill=False, zorder=8,
                           **({"edgecolor": color, "linewidth": .75} | kw)))


def points(ax, x, y, **kw):
    return ax.scatter(x, y, transform=PC, zorder=9, **kw)


def velocity(ax, x, y, u, v, stride, key=False, scale=3.0):
    x, y = np.meshgrid(x, y) if np.ndim(x) == 1 else (x, y)
    take = np.s_[::stride, ::stride]
    mask = np.isfinite(u[take] + v[take])
    qq = ax.quiver(x[take][mask], y[take][mask], u[take][mask], v[take][mask],
                   transform=PC, scale=scale, width=.005, minlength=0.2, zorder=6,
                   color="#152733", pivot="middle")
    if key and mask.any():
        key = ax.quiverkey(qq, .22, .11, .3, "0.3 m/s", labelpos="N",
                     fontproperties={"size": 5.4}, labelsep=.035,
                     zorder=10, color=INK)
        key.text.set_bbox(dict(facecolor="white", alpha=.82, linewidth=0, pad=.45))


def geo_gradient(x, y, t):
    lon, lat = np.meshgrid(x, y)
    geod = Geod(ellps="WGS84")
    dx = geod.inv(lon[:, :-2], lat[:, :-2], lon[:, 2:], lat[:, 2:])[2] / 1000
    dy = geod.inv(lon[:-2], lat[:-2], lon[2:], lat[2:])[2] / 1000
    grad = np.full_like(t, np.nan, dtype=float)
    gx = (t[1:-1, 2:] - t[1:-1, :-2]) / dx[1:-1, :]
    gy = (t[2:, 1:-1] - t[:-2, 1:-1]) / dy[:, 1:-1]
    grad[1:-1, 1:-1] = np.where(np.isfinite(t[1:-1, 1:-1]), np.hypot(gx, gy), np.nan)
    return grad


ALIGN = {
    1: (["abc", "def", "ghi"], ["adg", "beh", "cfi"]),
    2: (["abc", "def", "ghi", "jk"], ["adgj", "behk", "cfi"]),
    3: (["abc", "def", "ghi", "jkl"], ["adg", "beh", "cfi"]),
    4: (["abcde", "fghij", "klmno"], ["afk", "bgl", "chm", "din", "ejo"]),
    5: (["abc", "def"], ["ad", "be", "cf"]),
    6: (["abc", "def"], ["ad", "be", "cf"]),
    7: (["abcd", "efgh", "ijkl", "mnop"], ["aei", "bfj", "cgk", "dhl"]),
    8: (["ab", "de", "ghi"], ["cf"]),
}


def alignment(fig, number):
    path = os.environ.get("NATURE_FIGURE_SCRIPTS")
    if not path:
        return
    sys.path.insert(0, path)
    from audit_panel_alignment import require_matplotlib_panel_alignment
    rows, columns = ALIGN[number]
    panels = sorted([a for a in fig.axes if a.get_gid()], key=lambda a: a.get_gid())
    require_matplotlib_panel_alignment(
        fig, axes=panels, panel_ids=[a.get_gid() for a in panels],
        row_groups=[list(row) for row in rows], column_groups=[list(col) for col in columns],
        require_panel_labels=True, json_out=HERE / "logs" / f"align_F{number}.json",
        exemptions=[{"panels": ["b"], "checks": ["row", "panel-label"],
                     "reason": "North Sea locator maintains its conformal aspect across its wider longitude span."},
                    {"panels": ["i"], "checks": ["panel-width"],
                     "reason": "The right-hand statistics column has extra width for the decision labels."}]
        if number == 8 else (),
    )


def save(f, number):
    alignment(f, number)
    for ext in ("pdf", "svg", "png"):
        path = FIG / f"F{number}.{ext}"
        f.savefig(path, dpi=600)
        if ext == "svg":
            path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
    plt.close(f)
    print(f"F{number} rendered in three formats", flush=True)


def shelf_environment():
    f, g = new(176, 3, 3, hspace=.61, wspace=.15, top=.94, bottom=.10)
    d = np.load(DATA / "glorys_shelf_2024.npz")
    h = np.load(DATA / "hycom_shelf_20240815.npz")
    e = np.load(DATA / "etopo_shelf.npz")
    z = np.load(BASE / "source_data/Yellow.npz")
    x, y = d["x"], d["y"]
    t = d["sst"][7]
    # Every seasonal map uses the same twelve available monthly estimates per cell.
    departure = t - np.mean(d["sst"], axis=0)
    depth = np.where(e["z"] < 0, -e["z"], np.nan)
    layers = [
        ("Bathymetry", e["x"], e["y"], depth, C.deep, (0, 120), "Depth (m) · 1′", [0, 40, 80, 120], "max"),
        ("SST · 15 August 2024", h["x"], h["y"], h["temp"], C.thermal, (22, 32), "SST (°C) · GOFS native", [22, 26, 30], "both"),
        ("August SST departure", x, y, departure, C.balance, (-14, 14), "Temperature (°C) · 1/12°", [-14, 0, 14], "both"),
        ("SST gradient magnitude", h["x"], h["y"], geo_gradient(h["x"], h["y"], h["temp"]),
         C.amp, (0, .24), "Gradient (°C/km) · GOFS native", [0, .12, .24], "max"),
        ("August surface circulation", x, y, np.hypot(d["uo"], d["vo"]), C.speed, (0,.5),
         "Speed (m/s) · 1/12°", [0, .25, .5], "max"),
        ("August mixed layer", x, y, d["mlotst"], C.deep, (6, 15), "MLD (m) · 1/12°", [6, 9, 12, 15], "neither"),
        ("August temperature at 40.34 m", x, y, d["thetao"], C.thermal, (3, 32),
         "Potential temperature (°C) · 1/12°", [5, 15, 25, 32], "neither"),
        ("August surface salinity", x, y, d["so"], C.haline, (23, 34),
         "Practical salinity · 1/12°", [23, 27, 31, 34], "min"),
    ]
    for i, (name, xi, yi, vi, cm, lim, cb, ticks, ext) in enumerate(layers):
        a = geo(f, g[i//3, i%3], lon=i >= 6, lat=i % 3 == 0)
        title(a, i, name)
        mesh = gridplot(a, xi, yi, vi, cm, lim)
        bar(a, mesh, cb, ticks, y=-.21 if i>=6 else -.12, extend=ext)
        if i == 0:
            a.contour(e["x"], e["y"], depth, [20, 50, 80], colors=["#777e87", "#e5e3c2", "#ffffff"],
                      linewidths=.32, transform=PC, zorder=5)
            a.text(119.7, 39.5, "Bohai Sea", transform=PC, fontsize=5.8, color=INK, zorder=8,
                   bbox=dict(facecolor="#fffefa", alpha=.73, edgecolor="none", pad=.6))
            a.text(123.8, 35.0, "Yellow Sea", transform=PC, fontsize=5.8, color=INK, zorder=8,
                   bbox=dict(facecolor="#fffefa", alpha=.73, edgecolor="none", pad=.6))
            box(a, YTILE, "#f0b35a")
        if i == 4:
            velocity(a, x, y, d["uo"], d["vo"], 13, key=True)
    a = geo(f, g[2, 2], lon=True)
    title(a, 8, "Forecast and sampling support")
    cells(a, z["x"], z["y"], np.ones(len(z["x"])), ListedColormap(["#aac8cc"]), (0, 1))
    sites = z["sites"]
    points(a, z["x"][sites], z["y"][sites], facecolors="white", edgecolors=NAVY, s=7, linewidths=.48)
    box(a, YTILE)
    a.legend(handles=[Line2D([], [], color="#aac8cc", marker="s", lw=0, label="651 cells · 0.25°"),
                      Line2D([], [], color=NAVY, marker="o", markerfacecolor="white", lw=0,
                             label="24 virtual sites · EOF5"),
                      Line2D([], [], color=INK, lw=.65, label="63-cell shelf tile")],
             loc="upper center", bbox_to_anchor=(.5, -.16), ncol=2, frameon=False,
             markerscale=.66, columnspacing=.65, handletextpad=.25, handlelength=1.0)
    save(f, 1)


def fields():
    f, g = new(193, 4, 3, hspace=.36, wspace=.20, top=.94, bottom=.15)
    z = np.load(P6 / "archived_forecasts.npz")
    ost = np.load(P6 / "shelf_context.npz")
    hy = np.load(DATA / "hycom_shelf_20240815.npz")
    x, y = z["0_x"], z["0_y"]
    ref, a, b = [z[f"{i}_value"] for i in range(3)]
    assert np.array_equal(np.isfinite(ref), np.isfinite(a)) and np.array_equal(np.isfinite(a), np.isfinite(b))
    assert np.allclose(a-ref, z["4_value"], equal_nan=True, atol=2e-6)
    assert np.allclose(b-ref, z["5_value"], equal_nan=True, atol=2e-6)
    w = np.cos(np.deg2rad(y))[:, None] * np.isfinite(ref)
    w /= w.sum()
    q = -2 * w * (a-b)
    vis = (117.3, 127., 33.1, 41.1)
    # Choose the nearest native cell by axis independently, without filtering
    # candidates by value. A nearest land/missing pixel stays missing.
    def colocate(x_native, y_native, value):
        ix = abs(x_native[:, None] - x[None, :]).argmin(0)
        iy = abs(y_native[:, None] - y[None, :]).argmin(0)
        inside = (x[None, :] >= x_native[0]) & (x[None, :] <= x_native[-1])
        inside = inside & (y[:, None] >= y_native[0]) & (y[:, None] <= y_native[-1])
        return np.where(inside, value[np.ix_(iy, ix)] - ref, np.nan)

    ost_delta = colocate(ost["0_x"], ost["0_y"], ost["0_value"])
    hy_delta = colocate(hy["x"], hy["y"], hy["temp"])
    np.savez_compressed(DATA / "product_colocation.npz", x=x, y=y,
                        ostia_minus_oisst=ost_delta, hycom_minus_oisst=hy_delta)
    panels = [
        ("OISST · 0.25° daily", x,y,ref), ("OSTIA · 0.05° daily", ost["0_x"],ost["0_y"],ost["0_value"]),
        ("HYCOM · 00 UTC, native", hy["x"],hy["y"],hy["temp"]),
        ("EOF–AR · 0.25°", x,y,a), ("ExtraTrees · 0.25°", x,y,b), ("EOF–AR minus ExtraTrees", x,y,a-b),
        ("EOF–AR minus OISST", x,y,a-ref), ("ExtraTrees minus OISST", x,y,b-ref),
        ("Loss sensitivity · 0.25°", x,y,q*1000),
        ("OSTIA minus OISST", x,y,ost_delta), ("HYCOM minus OISST", x,y,hy_delta),
    ]
    for i, (name, xx, yy, v) in enumerate(panels):
        ax = geo(f, g[i//3, i%3], vis, lon=i>=9, lat=i%3==0)
        title(ax, i, name)
        cm, lim = (C.thermal, (22,32)) if i < 5 else (C.balance, (-8,8) if i==8 else (-3,3))
        mesh = gridplot(ax, xx, yy, v, cm, lim)
        if i in (0, 5, 8):
            strip(f, mesh, {0: [.087,.088,.22,.014], 5: [.393,.088,.22,.014],
                            8: [.706,.088,.22,.014]}[i],
                  {0: "SST (°C) · panels a–e", 5: "Difference (°C) · f–h,j,k",
                   8: "q × 10³ (°C) · panel i"}[i], None, extend="both")
    ax = f.add_subplot(g[3,2]); title(ax,11,"Co-located product differences")
    both = np.isfinite(ost_delta + hy_delta)
    bins = np.linspace(-4,4,33)
    ax.hist(ost_delta[both], bins=bins, histtype="step", color=TEAL, lw=1,
            label="OSTIA − OISST")
    ax.hist(hy_delta[both], bins=bins, histtype="step", color=ORANGE, lw=1,
            label="HYCOM − OISST")
    ax.axvline(0,c=GRAY,lw=.6,ls=":")
    ax.set(xlabel="Product difference (°C)",ylabel=f"Cells (n = {both.sum()})",xlim=(-4,4))
    ax.legend(frameon=False,loc="upper left",handlelength=1.4,handletextpad=.30,fontsize=5.5)
    save(f, 2)


def eof():
    f, g = new(195, 4, 3, wspace=.26, hspace=.64, top=.95, bottom=.09,
               height_ratios=[1, 1, 1, .83])
    z = np.load(DATA / "eof_replay.npz")
    x, y = z["x"], z["y"]
    res = {r: z[f"pred{r}"] - z["reference"] for r in (5, 20)}
    panels = [("EOF 1", z["modes"][:,0], C.balance, (-.12,.12)),
              ("EOF 2", z["modes"][:,1], C.balance, (-.12,.12)),
              ("EOF 3", z["modes"][:,2], C.balance, (-.12,.12)),
              ("OISST reference", z["reference"], C.thermal, (-2,17)),
              ("Rank 20 estimate · 24 sites", z["pred20"], C.thermal, (-2,17)),
              ("Rank 20 residual", res[20], C.balance, (-3,3)),
              ("Rank 5 residual · 24 sites", res[5], C.balance, (-3,3)),
              ("Loss sensitivity q", z["q"]*1000, C.balance, (-1.5,1.5)),
              ("Rank 20 truncation × q", z["truncation"]*1000, C.balance, (-.6,.6))]
    for i, (name, field, col, lim) in enumerate(panels):
        ax = geo(f, g[i//3, i%3], (117.3,127,33.1,41.25), lon=i in [6,7,8], lat=i%3==0)
        title(ax, i, name)
        m = cells(ax,x,y,field,col,lim)
        for a,b in [(4,20), (6,5)]:
            if i==a:
                sites=z[f"sites{b}"]
                points(ax,x[sites],y[sites],s=6,marker="o",facecolors="none",
                       edgecolors=INK,linewidths=.47)
        labels = {1: ("EOF loading · a–c", [-.12,0,.12]), 4: ("SST (°C) · d,e", [0,8,16]),
                  5: ("Residual (°C) · f,g", [-3,0,3]), 7: ("q × 10³ (°C)", [-1.5,0,1.5]),
                  8: ("Contribution × 10³ (°C²)", [-.6,0,.6])}
        if i in labels:
            label,ticks=labels[i]; bar(ax,m,label,ticks,y=-.21 if i>=6 else -.13,extend="both")
    ax=f.add_subplot(g[3,0]); title(ax,9,"Training variance")
    v=z["variance"]; modes=np.arange(1,31)
    ax.plot(modes,100*np.cumsum(v)[:30],color=NAVY,lw=1)
    for r, col in [(5,GRAY),(20,TEAL)]:
        ax.axvline(r,color=col,lw=.7,ls=":")
        ax.plot(r,100*np.cumsum(v)[r-1],"o",ms=3,color=col)
    ax.set(xlabel="EOF rank",ylabel="Cumulative variance (%)", xticks=[1,5,10,20,30])
    ax.yaxis.set_major_locator(ticker.MaxNLocator(4))
    ax=f.add_subplot(g[3,1]); title(ax,10,"Example score error")
    for row,r in enumerate([20,5]):
        error=z["q"]@res[r]
        ax.errorbar(error,row,xerr=1.96*z[f"score_sd{r}"],fmt="o",ms=3,
                    color=(TEAL if r==20 else GRAY),capsize=2)
    ax.axvline(0,color=GRAY,lw=.65,ls=":")
    ax.set(yticks=[0,1],yticklabels=["Rank 20","Rank 5"],ylim=(-.6,1.6),xlabel="Estimated − reference (°C²)")
    ax.xaxis.set_major_locator(ticker.MaxNLocator(4))
    ax=f.add_subplot(g[3,2]); title(ax,11,"365-day score coverage")
    df=pd.read_csv(BASE/"results/sparse.csv")
    df=df[(df.area=="Yellow") & (df.method=="paired-greedy")].sort_values("rank")
    ax.axhline(95,color=GRAY,lw=.65,ls=":")
    ax.plot(df["rank"],df.coverage*100,"o-",ms=3,lw=.8,color=TEAL)
    for rank,cov in zip(df["rank"],df.coverage):
        ax.annotate(str(round(cov*365)),(rank,cov*100),xytext=(0,6),textcoords="offset points",
                    fontsize=5.8,ha="center")
    ax.set(xlabel="EOF rank",ylabel="Coverage (%)",xticks=[5,10,20],ylim=(92,101))
    save(f,3)


def dynamic():
    f,g=new(166,4,5,height_ratios=[1,1,1,1.14],wspace=.10,hspace=.48,top=.89,bottom=.12)
    z=np.load(BASE/"source_data/Shelf_08.npz")
    replay=np.load(DATA/"mobile_Shelf.npz")
    displayed=(0,6,14,22,30)
    x,y=z["x"],z["y"]
    extent=(121.97,124.04,34.98,37.02)
    ticks=((122.5,123.5),(35.5,36.5))
    upper_maps=[]
    for i,t in enumerate(displayed):
        for channel in range(3):
            ax=geo(f,g[channel,i],extent,lat=i==0,lon=channel==2,ticks=ticks)
            if channel==0:
                upper_maps.append(ax)
                title(ax,i,f"{t+1} August")
                im=gridplot(ax,z["X"][0],z["Y"][:,0],z["T"][t],C.thermal,(23,32))
                for p,col,mark in [(0,INK,"s"),(1,"#faaf45","^")]:
                    ids=z["path"][:t+1,p]
                    ax.plot(x[ids],y[ids],transform=PC,lw=.78,c=col,zorder=7)
                    points(ax,x[ids[-1]],y[ids[-1]],marker=mark,facecolor=col,
                           edgecolor="white",linewidth=.5,s=15)
                velocity(ax,z["X"],z["Y"],z["U"][t],z["V"][t],13,key=i==0,scale=1.4)
                if i==0: strip(f,im,[.07,.040,.20,.012],"HYCOM SST (°C) · a–e",[23,26,29,32])
            elif channel==1:
                title(ax,i+5,f"{t+1} August")
                im=cells(ax,x,y,z["q"][t]*1000,C.balance,(-200,200))
                if i==0:
                    strip(f,im,[.37,.040,.20,.012],"q × 10³ (°C) · f–j",[-200,0,200],extend="both")
            else:
                title(ax,i+10,f"{t+1} August")
                im=cells(ax,x,y,replay["width"][t],C.tempo,(0,38))
                if i==0:
                    strip(f,im,[.67,.040,.20,.012],"Box width (°C) · k–o",[0,19,38])
    ax=f.add_subplot(g[3,:])
    f.canvas.draw()
    old_position=ax.get_position()
    left=upper_maps[0].get_position().x0
    right=upper_maps[-1].get_position().x1
    ax.set_position([left,old_position.y0,right-left,old_position.height])
    title(ax,15,"Daily score interval · no practical winner")
    stage,lower,upper,_,received=replay["stages"].T
    ax.axhspan(-.1,.1,color=ORANGE,alpha=.35)
    ax.axhline(0,color=GRAY,linestyle=":",linewidth=.65)
    ax.vlines(stage,lower,upper,color=TEAL,lw=.73,alpha=.76)
    ax.plot(stage,replay["target"],"o",ms=2.0,color=INK,label="HYCOM contrast")
    for t in displayed:
        ax.plot([t+1,t+1],[lower[t],upper[t]],color=NAVY,lw=1.35)
    ax.set(xlim=(.4,31.6),xticks=[t+1 for t in displayed],xlabel="August 2024 (day)",ylabel="Score interval (°C²)")
    ax.legend(frameon=False,loc="lower left",bbox_to_anchor=(.075,.01),handlelength=1,handletextpad=.3)
    f.legend(handles=[Line2D([],[],color=INK,marker="s",ms=3,lw=.8,label="Forecast-directed virtual vehicle"),
                      Line2D([],[],color="#da8d28",marker="^",ms=4,lw=.8,label="Virtual current-driven drifter")],
             frameon=False,ncol=2,loc="upper center",bbox_to_anchor=(.55,.99),columnspacing=1.7)
    save(f,4)


def math_map():
    f,g=new(147, 2, 3, hspace=.77, wspace=.40, top=.92, bottom=.12)
    z=np.load(DATA/"gaussian_operating_curves.npz")
    D,B,n=z["d"],z["B"],z["n"]
    raw="rho0.15_sigma0.25_raw"
    paired="rho0.15_sigma0.25_paired"
    ax=f.add_subplot(g[0,0]); title(ax,0,"Unpaired minimum cost")
    raw_min=z[raw+"_min"]
    cm=C.tempo.copy()
    cm.set_bad("#e7e5df")
    m=ax.pcolormesh(edges(B),edges(D),np.ma.masked_invalid(raw_min),cmap=cm,norm=PowerNorm(.55, vmin=1, vmax=64),rasterized=True)
    ax.contour(B,D,raw_min,levels=[8,16,32],colors=INK,linewidths=.48)
    ax.axhline(.1,color=INK,ls=":",lw=.65)
    ax.set(xlabel="Bias bound (°C)",ylabel="True effect (°C)",xlim=(0,.45),ylim=(0,1.5))
    ax.text(.30,.31,"No qualifying\ncost ≤64",fontsize=6,ha="center")
    ax=f.add_subplot(g[0,1]); title(ax,1,"Paired minimum cost")
    m=ax.pcolormesh(edges(B),edges(D),np.ma.masked_where(~np.isfinite(z[paired+"_min"]) | (z[paired+"_min"]>64), z[paired+"_min"]),cmap=cm,norm=PowerNorm(.55, vmin=1, vmax=64),rasterized=True)
    ax.contour(B,D,z[paired+"_min"],levels=[8,16,32],colors=INK,linewidths=.48)
    ax.axhline(.1,color=INK,ls=":",lw=.65)
    ax.set(xlabel="Bias bound (°C)",xlim=(0,.45),ylim=(0,1.5))
    ax.tick_params(labelleft=False)
    bar(ax,m,"Cost for ≥80% correct · a,b",[1,8,16,32,64],y=-.35)
    ax=f.add_subplot(g[0,2]); title(ax,2,"Risk when bias is ignored")
    risk=z[raw+"_ignore_risk"]*100
    im=ax.pcolormesh(edges(n),edges(B),risk,cmap=C.amp,vmin=0,vmax=100,rasterized=True)
    ax.contour(n,B,risk,levels=[5.0 + 1e-8],colors=TEAL,linewidths=1.25)
    ax.axhline(0,color=TEAL,lw=1.2)
    ax.annotate("5% at zero bias", (36,0), (20,.082), color=TEAL, fontsize=6,
                arrowprops={"arrowstyle":"-", "color":TEAL,"linewidth":.6})
    ax.set(xlabel="Unpaired reads",ylabel="Actual bias bound (°C)",xlim=(1,64),ylim=(0,.45))
    bar(ax,im,"Worst false declaration (%)",[5,50,100],y=-.35)
    ax=f.add_subplot(g[1,0]); title(ax,3,"Power at a fixed budget")
    for name,col,ls in [(raw,NAVY,"-"),(paired,ORANGE,"--"),
                        ("rho0.45_sigma0.25_raw",GRAY,":"),
                        ("rho0.15_sigma0.40_raw",PURPLE,"-.")]:
        B_index=1
        reads=32 if name.endswith("raw") else 16
        ax.plot(D,z[name+"_good"][:,B_index,reads-1]*100,color=col,lw=.95,ls=ls)
    ax.legend(handles=[Line2D([],[],c=NAVY,label="Raw · ρ = .15, σ = .25"),
                       Line2D([],[],c=ORANGE,ls="--",label="Paired · same noise"),
                       Line2D([],[],c=GRAY,ls=":",label="Raw · ρ = .45"),
                       Line2D([],[],c=PURPLE,ls="-.",label="Raw · σ = .40")],
              loc="lower right",frameon=False,handlelength=1.4,handletextpad=.35)
    ax.axhline(80,color=GRAY,lw=.6,ls=":")
    ax.set(xlabel="True effect (°C)",ylabel="Worst correct (%)",ylim=(0,103),xlim=(.1,1.5))
    ax=f.add_subplot(g[1,1]); title(ax,4,"Observation-cost trade-off")
    ix=np.abs(D-.6).argmin()
    for col,j,lab in [(NAVY,0,"Raw · no bias"),(PURPLE,1,"Raw · 0.204 °C bias"),
                      (GRAY,2,"Raw · 0.354 °C bias")]:
        ax.plot(n,z[raw+"_good"][ix,j]*100,c=col,lw=.95,label=lab)
    ax.plot(2*n,z[paired+"_good"][ix,0]*100,c=ORANGE,lw=.95,ls="--",label="Paired")
    ax.axhline(80,color=GRAY,lw=.6,ls=":")
    ax.set(xlabel="Paid units",ylabel="Worst correct (%)",xlim=(1,64),ylim=(0,103))
    ax.legend(loc="center right",frameon=False,handlelength=1.1,handletextpad=.36)
    ax=f.add_subplot(g[1,2]); title(ax,5,"Archived exact disclosure")
    df=pd.read_csv(P9/"MINIMUM_COST_RESULTS.csv").dropna()
    for key,col,lab in [("exact_count",NAVY,"Uniform price"),("exact_price",ORANGE,"Variable price")]:
        val=np.sort(df[key])
        ax.step(val,np.arange(1,len(val)+1)/len(val)*100,where="post",c=col,lw=1,label=lab)
    ax.text(.03,.91,"325 winner days\n40 practical ties",va="top",transform=ax.transAxes,fontsize=5.8)
    ax.set(xlabel="Minimum hindsight cost",ylabel="Winner days (%)",ylim=(0,103))
    ax.legend(loc="lower right",frameon=False,handlelength=1.1,handletextpad=.35)
    save(f,5)


def performance():
    f,g=new(147,2,3,wspace=.36,hspace=.52,top=.88,bottom=.12)
    df=pd.read_csv(DATA/"budget_replay.csv")
    paths=pd.read_csv(DATA/"catalogue_paths.csv.gz")
    original=pd.read_csv(BASE/"results/catalogue.csv")
    labels={"legacy":"Raw adaptive","paired_fixed":"Paired fixed",
            "paired_adaptive":"Paired adaptive","paired_sign":"Paired sign"}
    colors=dict(zip(labels,[GRAY,NAVY,TEAL,ORANGE]))
    styles=dict(zip(labels,["--",":","-","-."]))
    for index,metric in enumerate(("correct","wrong","abstain")):
        ax=f.add_subplot(g[0,index])
        title(ax,index,["Correct declaration","False declaration","No declaration"][index])
        for method,group in df[df["shift"]==1.5].groupby("method",sort=False):
            v=group[metric]/group.n*100
            ax.step(group.cap,v,where="post",c=colors[method],lw=1,ls=styles[method])
            if metric != "abstain":
                lo=group[f"{metric}_lo"]*100; hi=group[f"{metric}_hi"]*100
                ax.fill_between(group.cap,lo,hi,step="post",color=colors[method],alpha=.15,linewidth=0)
        if index==1:
            ax.axhline(5,color=ORANGE,ls=":",lw=.7)
            ax.text(21,6.2,"5% risk",fontsize=5.6,color=ORANGE)
            ax.set_ylim(-.4,30)
        if index==2:
            ax.set_ylim(0,103)
        ax.set(xlabel="Cumulative budget (units)",ylabel="Paths (%)" if index==0 else "",xlim=(1,32),
               xticks=[1,8,16,24,32])
    ax=f.add_subplot(g[1,0]); title(ax,3,"Cost at declaration")
    for method,gro in paths[paths["shift"]==1.5].groupby("method",sort=False):
        counts=gro[gro.declared!=0].cost.value_counts().reindex(np.arange(1,33),fill_value=0)
        ax.step(counts.index,counts/len(gro)*100,where="mid",c=colors[method],lw=.8,
                ls=styles[method])
    ax.set(xlabel="Cost at declaration (units)",ylabel="All paths at cost (%)",xlim=(1,32),ylim=(0,53),
           xticks=[1,8,16,24,32])
    ax.text(.97,.96,"Remainder censored at budget 32",va="top",ha="right",transform=ax.transAxes,fontsize=5.8)
    ax=f.add_subplot(g[1,1]); title(ax,4,"Archived offset comparison")
    for method, group in original.groupby("method",sort=False):
        row=group.iloc[-1]
        ax.errorbar(row.cost,100*row.correct,fmt="o",ms=3,c=colors[method])
        coliver=group.iloc[0]
        ax.plot([coliver.cost,row.cost],[100*coliver.correct,100*row.correct],color=colors[method],lw=.75)
        ax.plot(coliver.cost,100*coliver.correct,"o",mfc="white",mec=colors[method],ms=3,mew=.7)
    ax.text(.035,.05,"Open: no shift\nFilled: +1.5 °C",transform=ax.transAxes,fontsize=5.8)
    ax.set(xlabel="Mean paid cost (units)",ylabel="Correct declaration (%)",xlim=(6,26),ylim=(62,86))
    ax=f.add_subplot(g[1,2]); title(ax,5,"Post-calibration failure")
    risk=pd.read_csv(BASE/"results/risk.csv",dtype={"scenario":str})
    order=["1.5","coherent","mnar","alias"]
    view=risk[(risk.method=="paired_fixed")&risk.scenario.isin(order)].set_index("scenario").loc[order]
    p=view.wrong*100
    yy=np.arange(len(order))
    ax.errorbar(p,yy,xerr=[p-view.error_lo*100,view.error_hi*100-p],
                fmt="D",c=PURPLE,ms=3,capsize=1.6,lw=.7)
    ax.axvline(5,color=ORANGE,ls=":",lw=.7)
    ax.set(yticks=yy,yticklabels=["Shift","Coherent","MNAR","Alias"],ylim=(3.6,-.6),
           xlim=(0,86),xlabel="False declarations (%)")
    f.legend(handles=[Line2D([],[],c=colors[k],ls=styles[k],label=v,lw=1)
                      for k,v in labels.items()],frameon=False,ncol=4,loc="upper center",
             bbox_to_anchor=(.54,.984),handlelength=1.7)
    save(f,6)


def seasons():
    f,g=new(198,4,4,height_ratios=[1,1,1,1.06],wspace=.17,hspace=.47,top=.943,bottom=.10)
    d=np.load(DATA/"glorys_shelf_2024.npz")
    dep=d["sst"]-np.mean(d["sst"],axis=0)
    prof=pd.read_csv(P7/"glorys_teos10_section.csv")
    pick=prof[(prof.month=="2024-08") & prof.potential_temp_deg_c.notna()]
    available=pick.groupby("lon").depth_m.max()
    targets=[available.index[np.argmin(abs(available.index-123.5))],
             available.index[np.argmin(abs(available.index-122.0))]]
    for i,month in enumerate(pd.date_range("2024-01-01",periods=12,freq="MS")):
        ax=geo(f,g[i//4,i%4],lon=i>=8,lat=i%4==0)
        title(ax,i,month.strftime("%B"))
        m=gridplot(ax,d["x"],d["y"],dep[i],C.balance,(-14,14))
        if i in (1,7):
            points(ax,targets,[35.5,35.5],marker="|",s=22,color=INK,linewidths=.8)
    strip(f,m,[.34,.027,.31,.010],"SST departure from 2024 mean (°C) · 1/12°",
          [-14,-7,0,7,14],extend="both")
    temp=("potential_temp_deg_c","Potential temperature (°C)")
    sels=[temp,("practical_salinity","Practical salinity"),("sigma0_kg_m3","Sigma-0 (kg/m³)")]
    for i,(key,lab) in enumerate(sels):
        ax=f.add_subplot(g[3,i]); title(ax,12+i,["Temperature","Salinity","Potential density anomaly"][i])
        for month,col in [("2024-02",NAVY),("2024-08",ORANGE)]:
            for lon,ls in zip(targets,["-","--"]):
                arr=prof[(prof.month==month)&(prof.lon==lon)].sort_values("depth_m")
                ax.plot(arr[key],arr.depth_m,ls=ls,c=col,lw=1)
        ax.set(xlabel=lab,ylim=(82,0),yticks=[0,20,40,60,80],ylabel="Depth (m)" if i==0 else "")
        if i: ax.tick_params(labelleft=False)
        ax.xaxis.set_major_locator(ticker.MaxNLocator(4))
    ax=f.add_subplot(g[3,3]); title(ax,15,"Section locations")
    ax.axis("off")
    ax.legend(handles=[Line2D([],[],c=NAVY,label="February"),Line2D([],[],c=ORANGE,label="August"),
                       *[Line2D([],[],c=GRAY,ls=ls,label=f"{lon:.2f}° E, 35.5° N")
                         for lon,ls in zip(targets,["-","--"])]],frameon=False,loc="upper left")
    ax.text(.03,.07,"GLORYS12 profiles\nTEOS-10 density\nNative depth levels",transform=ax.transAxes,
            fontsize=6.2,va="bottom")
    save(f,7)


def regions():
    lim=3
    f,g=new(162,3,3,height_ratios=[1,1,1],width_ratios=[1,1,1.22],
            hspace=.61,wspace=.28,top=.95,bottom=.105)
    r=pd.read_csv(BASE/"results/sparse.csv")
    o=pd.read_csv(BASE/"results/ocean.csv")
    for i,(name,region,extent,tile) in enumerate([("Shelf","shelf",SHELF,YTILE),
                                                 ("NorthSeaWide","north",NORTH,NTILE)]):
        hy=np.load(DATA/f"hycom_{region}_20240815.npz")
        z=np.load(BASE/f"source_data/{name}.npz")
        ax=geo(f,g[0,i],extent,region,lon=True,lat=i==0,
               ticks=((120,125),(34,38)) if not i else ((0,5,10),(52,56,60)))
        title(ax,i,["Yellow–Bohai","North Sea"][i]+" · HYCOM")
        mesh=gridplot(ax,hy["x"],hy["y"],hy["temp"],C.thermal,(12,32))
        box(ax,tile,INK)
        if i==0:
            bar(ax,mesh,"15 August SST (°C) · a,b",[12,17,22,27,32],y=-.27)
        ex=(tile[0]-.06,tile[1]+.05,tile[2]-.04,tile[3]+.04)
        ax=geo(f,g[1,i],ex,region,lon=True,lat=i==0,
               ticks=((122.5,123.5),(35.5,36.5)) if not i else ((1.5,2.5),(55.5,56.5)))
        title(ax,i+3,["Yellow Sea tile","North Sea tile"][i])
        mesh=cells(ax,z["x"],z["y"],z["gap"],C.balance,(-lim,lim))
        sites=z["sites"]
        points(ax,z["x"][sites],z["y"][sites],s=10,facecolors="white",
               edgecolors=NAVY,linewidths=.55)
        if i==0: bar(ax,mesh,"Forecast difference (°C) · d,e",[-lim,0,lim],y=-.26,extend="both")
    ax=f.add_subplot(g[0,2]); title(ax,2,"Retrospective sparse coverage")
    methods=["LS","GLS","ridge","Bayes","Huber","GP","c-greedy","paired-greedy"]
    for reg,c,mark in [("Shelf",NAVY,"o"),("NorthSeaWide",ORANGE,"^")]:
        view=r[(r.area==reg)&(r["rank"]==5)].set_index("method").loc[methods]
        vals=view.coverage*100
        ax.plot(vals,np.arange(len(methods)),ls="none",marker=mark,ms=3.2,c=c)
    ax.set(yticks=np.arange(len(methods)),yticklabels=["LS","GLS","Ridge","Bayes","Huber","GP",
            "Greedy","Paired"],ylim=(7.55,-.55),xlabel="Covered days (%)",xlim=(88,98))
    ax.axvline(95,color=GRAY,lw=.66,ls=":")
    ax=f.add_subplot(g[1,2]); title(ax,5,"Regional practical decisions")
    for i,(reg,c,mark) in enumerate([("Shelf",NAVY,"o"),("NorthSeaWide",ORANGE,"^")]):
        metric=r[(r.area==reg)&(r["rank"]==5)&(r.method=="paired-greedy")].iloc[0]
        vals=np.array([metric.correct,metric.wrong,metric.abstain])*100
        ax.scatter(vals,np.arange(3)+(i-.5)*.18,c=c,marker=mark,s=13)
        for k,v in enumerate(vals): ax.text(v+2,k+(i-.5)*.18,f"{v:.1f}",fontsize=5.4,va="center")
    ax.set(yticks=np.arange(3),yticklabels=["Correct","False","Abstain"],ylim=(2.5,-.5),
           xlim=(-3,100),xlabel="365 reference days (%)")
    ax=f.add_subplot(g[2,0]); title(ax,6,"Virtual network score width")
    dy=pd.read_csv(BASE/"results/ocean_daily.csv")
    for i,(reg,c) in enumerate([("Shelf",NAVY),("NorthSeaWide",ORANGE)]):
        for rule,ls in [("target","-"),("random","--")]:
            view=dy[(dy.area==reg)&(dy.rule==rule)&(dy.month==8)]
            ax.plot(np.arange(1,len(view)+1),view.width,color=c,ls=ls,lw=.9)
    ax.set(xlabel="August 2024 (day)",ylabel="Mean width (°C²)",xticks=[1,15,31])
    ax=f.add_subplot(g[2,1]); title(ax,7,"Cost and timely constraints")
    for i,(reg,c,mark) in enumerate([("Shelf",NAVY,"o"),("NorthSeaWide",ORANGE,"^")]):
        view=o[(o.area==reg)&(o.month==8)&(o.rule=="target")].iloc[0]
        ax.plot(view.cost,view.received,ls="none",marker=mark,ms=4,c=c)
        ax.annotate(["Yellow","North"][i],(view.cost,view.received),xytext=(4,3) if i==0 else (4,-7),
                    textcoords="offset points",fontsize=5.8)
    ax.set(xlabel="Mean daily cost (units)",ylabel="Mean timely constraints",xlim=(12.5,15.5),ylim=(3.15,4.15))
    ax=f.add_subplot(g[2,2]); title(ax,8,"Virtual network decisions")
    for i,(reg,c,mark) in enumerate([("Shelf",NAVY,"o"),("NorthSeaWide",ORANGE,"^")]):
        ax.plot([0,0,100],np.arange(3)+(i-.5)*.18,ls="none",marker=mark,ms=4,color=c)
    ax.set(yticks=np.arange(3),yticklabels=["Correct","False","Abstain"],ylim=(2.5,-.5),
           xlim=(-4,104),xticks=[0,50,100],xlabel="992 August path-days (%)")
    f.legend(handles=[Line2D([],[],c=NAVY,marker="o",ms=3,lw=0,label="Yellow Sea"),
                      Line2D([],[],c=ORANGE,marker="^",ms=4,lw=0,label="North Sea"),
                      Line2D([],[],c=GRAY,lw=.8,label="Directed"),
                      Line2D([],[],c=GRAY,lw=.8,ls="--",label="Random")],
             frameon=False,ncol=4,loc="lower center",bbox_to_anchor=(.52,.009))
    save(f,8)


if __name__=="__main__":
    routines=(shelf_environment,fields,eof,dynamic,math_map,performance,seasons,regions)
    for k in (list(map(int,sys.argv[1:])) or range(1,9)):
        routines[k-1]()
