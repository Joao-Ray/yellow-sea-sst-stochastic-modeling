"""Render plates using only native samples, derived fields and documented masks."""

from empirical import Z, W, DATES, yellow_ostia
from pathlib import Path
import json
import calendar
import numpy as np
import pandas as pd
import netCDF4 as nc
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.ticker import MaxNLocator, FuncFormatter
from matplotlib.colors import TwoSlopeNorm
import shapefile
import empirical

mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "axes.titlesize": 9,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "svg.hashsalt": "sst5",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "text.color": "#162d3c",
        "axes.labelcolor": "#243a45",
    }
)
P4 = Path("../phase_04_validation")
LAT, LON = Z["lat"], Z["lon"]
O, A, E, T, V = [Z[k] for k in ("O", "A", "E", "T", "V")]
DAY = DATES.get_loc("2024-08-15")
COAST = []
for sh in shapefile.Reader(str(W / "coast.zip")).shapes():
    for a, b in zip(sh.parts, list(sh.parts[1:]) + [len(sh.points)]):
        p = np.asarray(sh.points[a:b])
        idx = np.flatnonzero(
            (p[:, 0] > 115) & (p[:, 0] < 129) & (p[:, 1] > 30) & (p[:, 1] < 43)
        )
        COAST.extend(
            p[q[::2]]
            for q in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
            if len(q) > 5
        )


def regular(v, lon, lat):
    xx, yy = np.unique(lon), np.unique(lat)
    g = np.full((len(yy), len(xx)), np.nan)
    g[np.searchsorted(yy, lat), np.searchsorted(xx, lon)] = v
    return xx, yy, g


class Plate:
    def __init__(self, number, title, sub, rows, cols):
        self.number = number
        self.fig, self.ax = plt.subplots(
            rows,
            cols,
            figsize=(9.4, 1.0 + rows * (2.62 if cols <= 3 else 2.32)),
            layout="constrained",
        )
        self.axes = self.ax.ravel()
        self.fig.suptitle(
            title + "\n" + sub, x=0.02, ha="left", weight="semibold", fontsize=11
        )
        self.data = {}

    def title(self, index, title):
        a = self.axes[index]
        a.set_title(f"{chr(97 + index)}   {title}", loc="left", weight="semibold")
        return a

    def map(
        self,
        index,
        title,
        value,
        limits,
        label,
        lon=LON,
        lat=LAT,
        cm=None,
        contours=None,
        quiver=None,
    ):
        a = self.title(index, title)
        xx, yy, g = regular(value, lon, lat)
        self.data.update({f"{index}_x": xx, f"{index}_y": yy, f"{index}_value": g})
        dx = np.min(np.diff(xx)) / 2
        dy = np.min(np.diff(yy)) / 2
        lo, hi = limits
        cmap = mpl.colormaps[cm or ("RdBu_r" if lo < 0 < hi else "viridis")].copy()
        cmap.set_bad("#edf1f3")
        im = a.imshow(
            np.ma.masked_invalid(g),
            origin="lower",
            interpolation="none",
            extent=[xx[0] - dx, xx[-1] + dx, yy[0] - dy, yy[-1] + dy],
            aspect=1 / np.cos(np.deg2rad(yy.mean())),
            cmap=cmap,
            norm=TwoSlopeNorm(0, lo, hi)
            if lo < 0 < hi
            else mpl.colors.Normalize(lo, hi),
        )
        if contours is not None:
            a.contour(
                xx,
                yy,
                g,
                levels=contours,
                colors="#26364b",
                alpha=0.65,
                linewidths=0.32,
            )
        if quiver is not None:
            x, y, u, v = quiver
            self.data.update(
                {
                    f"{index}_u": u,
                    f"{index}_v": v,
                    f"{index}_vector_x": x,
                    f"{index}_vector_y": y,
                }
            )
            q = a.quiver(x, y, u, v, color="#fbfbfb", scale=4.8, width=0.005)
            a.quiverkey(
                q,
                0.93,
                0.95,
                0.25,
                "0.25 m/s",
                color="#224958",
                labelpos="W",
                fontproperties={"size": 6},
            )
        if len(xx) > 12:
            a.add_collection(LineCollection(COAST, colors="#354756", linewidth=0.35))
            a.set(
                xlim=(117.25, 126.75),
                ylim=(33.15, 41.05),
                xticks=[118, 121, 124],
                yticks=[34, 37, 40],
            )
            a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}°E"))
            a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}°N"))
        else:
            a.set_xticks([xx[0], xx[-1]])
            a.set_yticks([yy[0], yy[-1]])
            a.xaxis.set_major_formatter(
                FuncFormatter(
                    lambda v, _: (
                        f"{abs(v if v <= 180 else v - 360):.1f}°{'E' if v <= 180 else 'W'}"
                    )
                )
            )
            a.yaxis.set_major_formatter(
                FuncFormatter(lambda v, _: f"{abs(v):.1f}°{'N' if v >= 0 else 'S'}")
            )
        a.tick_params(length=2, labelsize=6.5)
        cb = self.fig.colorbar(
            im,
            ax=a,
            orientation="horizontal",
            pad=0.07,
            shrink=0.88,
            aspect=25,
            extend="both",
        )
        cb.set_label(label, labelpad=0, size=7)
        cb.locator = MaxNLocator(4)
        cb.update_ticks()
        cb.ax.tick_params(labelsize=6.5, length=2)

    def finish(self):
        self.fig.set_facecolor("white")
        for ext in ("pdf", "svg", "png"):
            self.fig.savefig(
                f"figures/Figure_{self.number}.{ext}", dpi=600 if ext == "png" else 240
            )
        np.savez_compressed(f"source_data/Figure_{self.number}.npz", **self.data)
        plt.close(self.fig)
        print(self.number, flush=True)


def native_ostia():
    meta = json.load((W / "ostdata.meta").open())["metadata"]
    ts = np.concatenate(
        [empirical.tr.decode(W / f"ost_time_{j}", meta, "time") for j in (0, 1)]
    )[:16344]
    target = (
        pd.to_datetime(ts, unit="s", origin="1981-01-01")
        .normalize()
        .get_loc(DATES[DAY])
    )
    ys = np.unique(np.round(-89.975 + np.arange(3600) * 0.05, 3))
    xs = np.unique(np.round(-179.975 + np.arange(7200) * 0.05, 3))
    iy = np.flatnonzero((ys >= 33) & (ys <= 41.2))
    ix = np.flatnonzero((xs >= 117.1) & (xs <= 127))
    grid = np.full((len(iy), len(ix)), np.nan)
    for j in np.unique(iy // 16):
        for k in np.unique(ix // 16):
            p = W / f"ost_analysed_sst_5.{j}.{k}"
            if p.exists():
                a, b = iy // 16 == j, ix // 16 == k
                v = empirical.tr.decode(p, meta, "analysed_sst")[target - 14850]
                grid[np.ix_(a, b)] = v[np.ix_(iy[a] % 16, ix[b] % 16)] - 273.15
    xx, yy = np.meshgrid(xs[ix], ys[iy])
    return xx, yy, grid


c, d = "°C", "°C²"
q = dict(np.load(W / "marine.npz"))
X, Y = q["X"], q["Y"]
month = 19
Xo, Yo, ost_day = native_ostia()
p = Plate(
    1,
    "The Yellow–Bohai Sea across observational scales",
    "August 2024  /  foundation SST and monthly ocean state",
    2,
    3,
)
p.map(
    0,
    "OSTIA foundation SST, 15 Aug",
    ost_day,
    (17, 32),
    c,
    Xo,
    Yo,
    "inferno",
    [20, 24, 28],
)
with nc.Dataset(W / "phase5_etopo.nc") as f:
    name = next(k for k in f.variables if k not in ("latitude", "longitude"))
    xo, yo = np.meshgrid(np.array(f["longitude"][:]), np.array(f["latitude"][:]))
    depth = -f[name][:].astype(float).filled(np.nan)
    if depth.shape != xo.shape:
        depth = depth.T
p.map(
    1,
    "ETOPO1 bathymetry",
    np.where(depth > 0, depth, np.nan),
    (0, 115),
    "m",
    xo,
    yo,
    "Blues",
    [20, 50, 80],
)
sl = np.s_[::8, ::8]
u, v = q["u"][month], q["v"][month]
p.map(
    2,
    "GLORYS12 surface currents",
    np.hypot(u, v),
    (0, 0.45),
    "m s⁻¹",
    X,
    Y,
    "magma",
    quiver=(X[sl], Y[sl], u[sl], v[sl]),
)
p.map(3, "Mixed-layer depth", q["M"][month], (0, 24), "m", X, Y, "viridis", [5, 10, 20])
p.map(
    4,
    "Surface temperature gradient",
    q["grad"][month],
    (0, 0.10),
    "°C km⁻¹",
    X,
    Y,
    "magma",
)
p.map(
    5,
    "29 m minus surface density",
    q["dr"][month],
    (0, 7),
    "kg m⁻³",
    X,
    Y,
    "YlGnBu",
    [1, 3, 5],
)
p.finish()

p = Plate(
    2,
    "Frozen forecasts and their verification field",
    "30-day archived predictions for 15 August 2024  /  original 0.25° grid",
    2,
    4,
)
for j, (name, x) in enumerate(
    zip(["OISST verification", "EOF-AR", "ExtraTrees", "VAR"], [O, E, T, V])
):
    p.map(j, name, x[DAY], (17, 32), c, cm="inferno")
for j, (name, x) in enumerate(
    zip(
        ["EOF-AR − OISST", "ExtraTrees − OISST", "VAR − OISST", "ExtraTrees − EOF-AR"],
        [E - O, T - O, V - O, T - E],
    ),
    4,
):
    p.map(j, name, x[DAY], (-4, 4), c)
p.finish()

S = yellow_ostia()
good = np.isfinite(A + S)
n = good.sum(0)


def cm(x):
    return np.nansum(np.where(good, x, np.nan), 0) / np.where(n >= 30, n, np.nan)


p = Plate(
    3,
    "Product differences project onto forecast disagreement",
    "2023–2025 nights  /  triple overlap, at least 30 days per mean",
    2,
    3,
)
p.map(0, "OISST", cm(O), (7, 24), c, cm="inferno")
p.map(1, "RSS AMSR2", cm(A), (7, 24), c, cm="inferno")
p.map(2, "OSTIA, sampled", cm(S), (7, 24), c, cm="inferno")
p.map(3, "OISST minus AMSR2", cm(O - A), (-1.8, 1.8), c)
p.map(4, "OISST minus OSTIA", cm(O - S), (-1.8, 1.8), c)
p.map(5, "Loss contrast: AMSR2 minus OISST", cm(2 * (E - T) * (O - A)), (-1.6, 1.6), d)
p.finish()

v = pd.read_csv(P4 / "logs/local_bounds.csv")
assert np.allclose(v.lat, LAT) and np.allclose(v.lon, LON)
p = Plate(
    4,
    "The gap between feasibility and an ambiguous ranking",
    "Cellwise two-product RMS constraints  /  scenario radius r = 0.55R",
    2,
    3,
)
for i, (ttl, z, lim, unit) in enumerate(
    [
        ("Feasibility radius", v.R / 2, (0, 2), c),
        ("Tie radius", v.tie, (0, 2), c),
        ("Tie radius minus feasible radius", v.tie - v.R / 2, (0, 0.35), c),
        ("Lower contrast bound", v.lower, (-2, 2), d),
        ("Upper contrast bound", v.upper, (-2, 2), d),
        ("Interval width", v.upper - v.lower, (0, 3), d),
    ]
):
    p.map(i, ttl, z, lim, unit)
p.finish()

p = Plate(
    5,
    "Held stations expose the calibration gap",
    "Platform and year split  /  20 km and three hours",
    1,
    3,
)
p.map(0, "Valid night fraction", np.isfinite(A).mean(0), (0, 0.75), "fraction")
a = p.title(1, "Observed RMS against iQuam")
x = pd.read_csv(P4 / "logs/matching.csv").query("km==20 and h==3").set_index("split")
p.data.update({"matching": x[["O", "A", "R", "upperO", "upperA"]].to_numpy()})
for j, k in enumerate(("O", "A")):
    a.plot(x.loc[["cal", "hold"], k], [j, j], color="#9eb5c0", lw=2)
    a.scatter(
        x.loc["cal", k],
        j,
        marker="o",
        color="#167b7c",
        s=40,
        label="Calibration" if j == 0 else None,
    )
    a.scatter(
        x.loc["hold", k],
        j,
        marker="D",
        color="#bb5039",
        s=38,
        label="Held platforms" if j == 0 else None,
    )
    a.scatter(
        x.loc["cal", "upper" + k],
        j,
        marker="|",
        color="#172f45",
        s=170,
        label="Upper limit" if j == 0 else None,
    )
a.set(
    yticks=[0, 1],
    yticklabels=["OISST", "AMSR2"],
    xlabel="RMS discrepancy (°C)",
    ylim=(-0.4, 1.8),
    xlim=(0, 3.4),
)
a.grid(axis="x", color="#e2e9ec")
a.legend(frameon=False, fontsize=6.5, loc="upper left")
a = p.title(2, "Feasibility on the holdout")
cap = x.loc["cal", "upperO"] + x.loc["cal", "upperA"]
obs = x.loc["hold", "R"]
a.barh([0, 1], [cap, obs], color=["#167b7c", "#bb5039"], height=0.36)
a.set(
    yticks=[0, 1],
    yticklabels=["Sum of limits", "Product distance"],
    xlabel="RMS (°C)",
    xlim=(0, 3.7),
)
for y, k in enumerate([cap, obs]):
    a.text(k + 0.05, y, f"{k:.2f}", va="center", size=8)
a.grid(axis="x", color="#e2e9ec")
p.finish()

p = Plate(
    6,
    "Daily inference under serial dependence and biased observations",
    "1,600 evaluation paths in each of eight scenarios  /  nominal 95% intervals",
    2,
    2,
)
qsim = pd.read_csv("results/daily.csv")
methods = [
    "Naive",
    "HAC29",
    "HAC59",
    "Batch91",
    "Null ref",
    "Null blend",
    "Variance + bias",
]
order = json.load(open("results/daily_design.json"))["scenarios"]
for j, key in enumerate(("coverage", "wrong", "correct", "abstain")):
    a = p.title(
        j,
        dict(
            coverage="Population coverage",
            wrong="False directional decisions",
            correct="Correct directional decisions",
            abstain="Abstention",
        )[key],
    )
    v = qsim.pivot(index="scenario", columns="method", values=key).reindex(
        index=[x[0] for x in order], columns=methods
    )
    p.data[key] = v.to_numpy()
    a.imshow(v, cmap="magma", vmin=0, vmax=1, aspect="auto")
    a.set_yticks(range(len(v)), [x.replace("_", " ") for x in v.index], fontsize=7)
    a.set_xticks(
        range(len(methods)),
        ["Naive", "HAC29", "HAC59", "Batch91", "Null O", "Null mix", "Var + bias"],
        rotation=27,
        ha="right",
        fontsize=7,
    )
    for (y, x), z in np.ndenumerate(v.to_numpy()):
        a.text(
            x,
            y,
            "·" if not np.isfinite(z) else f"{100 * z:.0f}",
            ha="center",
            va="center",
            color="white" if not np.isfinite(z) or z < 0.57 else "#211727",
            fontsize=6,
        )
p.finish()

mu = np.load(W / "clim.npz")["mu"]
p = Plate(
    7,
    "The seasonal cycle changes the spatial pattern of skill",
    "Monthly OISST anomaly with the sign of the 30-day frozen forecast contrast",
    3,
    4,
)
for j in range(12):
    keep = DATES.month == j + 1
    z = (O - mu)[keep].mean(0)
    diff = ((E - O) ** 2 - (T - O) ** 2)[keep].mean(0)
    share = np.average(diff > 0, weights=Z["w"]) * 100
    p.map(
        j, f"{calendar.month_abbr[j + 1]}  /  Tree lower at {share:.0f}%", z, (-3, 3), c
    )
    g = p.axes[j]
    xx, yy, a = regular(diff, LON, LAT)
    g.contour(
        xx, yy, np.ma.masked_invalid(a), levels=[0], colors="#102834", linewidths=0.41
    )
    p.data[f"{j}_contrast"] = a
p.finish()

p = Plate(
    8,
    "Ranking sensitivity to geographic transfer",
    "Common Ridge and ExtraTrees models  /  OISST verification, 2023–2025",
    3,
    3,
)
xr = dict(np.load(W / "phase5_regions.npz"))
for i, (region, label) in enumerate(
    zip(
        ["Yellow–Bohai", "NorthSea", "Pacific"],
        ["Yellow–Bohai", "North Sea", "Equatorial Pacific"],
    )
):
    for j, mode in enumerate(("direct", "scaled", "local")):
        key = region + "_" + mode + "_"
        g = 22 if j == 0 else 0.70
        p.map(
            i * 3 + j,
            label + " · " + mode,
            xr[key + "D"],
            (-g, g),
            d,
            xr[key + "lon"],
            xr[key + "lat"],
        )
p.finish()

p = Plate(
    9,
    "Extreme events expose uneven prediction intervals",
    "OISST-defined episodes in 2025  /  1991–2020 threshold baseline",
    2,
    3,
)
ev = dict(np.load(W / "phase5_events.npz"))
for j, (key, name, limit, label) in enumerate(
    [
        ("cold_fraction", "Cold-event fraction", (0, 0.12), "fraction"),
        ("warm_fraction", "Warm-event fraction", (0, 0.75), "fraction"),
        ("width_adaptive", "Adaptive interval width", (1, 12), c),
        ("cold_fixed", "Cold coverage · fixed", (0, 1), "fraction"),
        ("cold_seasonal", "Cold coverage · seasonal", (0, 1), "fraction"),
        ("cold_adaptive", "Cold coverage · adaptive", (0, 1), "fraction"),
    ]
):
    p.map(j, name, ev[key], limit, label, cm="cividis" if "coverage" in name else None)
p.finish()
