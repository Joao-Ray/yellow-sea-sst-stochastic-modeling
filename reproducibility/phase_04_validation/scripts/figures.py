from diagnose import *
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import shapefile
from matplotlib.collections import LineCollection

mpl.rcParams.update(
    {
        "font.size": 8,
        "axes.titlesize": 9,
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "svg.hashsalt": "sst4",
        "axes.titleweight": "bold",
        "text.color": "#163047",
    }
)
coast = []
for sh in shapefile.Reader(str(W / "coast.zip")).shapes():
    for a, b in zip(sh.parts, list(sh.parts[1:]) + [len(sh.points)]):
        p = np.asarray(sh.points[a:b])
        j = np.flatnonzero(
            (p[:, 0] > 116) & (p[:, 0] < 128) & (p[:, 1] > 32) & (p[:, 1] < 42)
        )
        for q in np.split(j, np.flatnonzero(np.diff(j) > 1) + 1):
            if len(q) > 9:
                coast.append(p[q[::4]])


def save(fig, k):
    for fmt in ["pdf", "svg", "png"]:
        fig.savefig(
            "figures/" + k + "." + fmt,
            dpi=600 if fmt == "png" else 165,
            facecolor="white",
        )
    plt.close(fig)
    print(k, flush=True)


def layout(k, title, n=6, cols=3):
    fig, ax = plt.subplots(
        n // cols, cols, figsize=(8.4, 3.04 * (n // cols) + 0.55), layout="constrained"
    )
    fig.suptitle(k + "    " + title, fontsize=12, weight="bold")
    return fig, ax.ravel()


def panel(a, j, title, f, L, U, unit, cmap=None, geo=True, xx=lon, yy=lat):
    cm = cmap or ("RdBu_r" if L < 0 < U and abs(L + U) < 1e-6 else "viridis")
    if geo:
        xs = np.unique(xx)
        ys = np.unique(yy)
        arr = np.full((len(ys), len(xs)), np.nan)
        arr[np.searchsorted(ys, yy), np.searchsorted(xs, xx)] = f
        if xx.ndim == 1 and xx.size == 651:
            xs = np.arange(117.125, 128, 0.25)
            ys = np.arange(31.125, 42, 0.25)
            arr = np.full((44, 44), np.nan)
            arr[m] = f
        dx = np.diff(xs).min() / 2
        dy = np.diff(ys).min() / 2
        im = a.imshow(
            arr,
            origin="lower",
            interpolation="none",
            extent=[xs.min() - dx, xs.max() + dx, ys.min() - dy, ys.max() + dy],
            vmin=L,
            vmax=U,
            cmap=cm,
            aspect=1 / np.cos(np.deg2rad(yy.mean())),
        )
        if xx.size >= 651:
            a.add_collection(LineCollection(coast, colors="#253e4d", linewidths=0.36))
            a.set(
                xlim=(117.3, 126.7),
                ylim=(33, 41),
                xticks=[118, 121, 124],
                yticks=[34, 37, 40],
            )
        else:
            a.set_xticks([xs[0], xs[len(xs) // 2], xs[-1]])
        a.set_facecolor("#edf0f1")
        a.xaxis.set_major_formatter(
            mpl.ticker.FormatStrFormatter("%g°E" if xx.size >= 651 else "%.1f°E")
        )
        a.yaxis.set_major_formatter(mpl.ticker.FormatStrFormatter("%g°N"))
        a.tick_params(labelsize=7, length=2)
    else:
        im = a.imshow(f, cmap=cm, vmin=L, vmax=U, aspect="auto")
    a.set_title(f"({chr(97 + j)})  " + title, loc="left")
    cb = a.figure.colorbar(
        im,
        ax=a,
        orientation="horizontal",
        pad=0.035,
        shrink=0.9,
        aspect=26,
        extend="both",
    )
    cb.set_label(unit, labelpad=0)
    cb.ax.tick_params(labelsize=7, length=2)


def group(k, title, rows, cols=3):
    fig, axes = layout(k, title, len(rows), cols)
    for j, row in enumerate(rows):
        panel(axes[j], j, *row)
    return fig, axes


c = "°C"
d = "°C²"
i = dt.get_loc("2024-08-15")
mu = np.load(W / "clim.npz")["mu"]
rows = [
    (name, f[i], 17, 33, c, "inferno")
    for name, f in zip(["OISST", "EOF-AR", "ExtraTrees", "VAR"], [O, E, T, V])
] + [
    (name, (f - O)[i], -4, 4, c)
    for name, f in zip(
        ["EOF − O", "Tree − O", "VAR − O", "Tree − EOF"], [E, T, V, T - E + O]
    )
]
save(
    group("B", "Archived 30-day forecasts   /   15 August 2024   •   0.25°", rows, 4)[
        0
    ],
    "B",
)
rows = [
    (dt[dt.month == j][0].strftime("%B"), (O - mu)[dt.month == j].mean(0), -3, 3, c)
    for j in range(1, 13)
]
save(group("E", "OISST anomalies   /   2023–25 relative to 1991–2020", rows, 4)[0], "E")
q = dict(np.load(W / "marine.npz"))
X, Y = q["X"], q["Y"]


def native(name, k, l, h, unit, cm=None):
    return (name, q[k][19], l, h, unit, cm, True, X, Y)


q["speed"] = np.hypot(q["u"], q["v"])
geo = pd.read_csv(P / "logs/geography.csv")
assert np.allclose(geo.lat, lat)
for key, title, rows in [
    (
        "A",
        "GLORYS12 monthly fields   /   August 2024   •   1/12°",
        [
            native("Near surface", "temp", 17, 33, c, "inferno"),
            native("Gradient", "grad", 0, 0.15, "°C km⁻¹"),
            native("Current speed", "speed", 0, 0.5, "m s⁻¹"),
            native("Mixed layer", "M", 0, 35, "m"),
            native("Surface advection", "adv", -0.4, 0.4, "°C day⁻¹"),
            (
                "OISST anomaly · 0.25°",
                (O - mu)[(dt.year == 2024) & (dt.month == 8)].mean(0),
                -4,
                4,
                c,
            ),
        ],
    ),
    (
        "F",
        "Water column   /   August 2024   •   monthly reanalysis",
        [
            ("Depth · sampled", geo.depth.values, 0, 100, "m", "Blues"),
            native("29.44 m potential T", "sub", 4, 24, c, "inferno"),
            native("Bottom temperature", "bottom", 4, 24, c, "inferno"),
            native("Density contrast", "dr", 0, 7, "kg m⁻³"),
            native("Mixed layer", "M", 0, 35, "m"),
            native("Current speed", "speed", 0, 0.5, "m s⁻¹"),
        ],
    ),
]:
    fig, ax = group(key, title, rows)
    sl = np.s_[::8, ::8]
    a = ax[2 if key == "A" else 5]
    vec = a.quiver(
        X[sl],
        Y[sl],
        q["u"][19][sl],
        q["v"][19][sl],
        color="white",
        scale=3.8,
        width=0.006,
    )
    a.quiverkey(
        vec,
        0.79,
        0.93,
        0.25,
        "0.25 m/s",
        labelpos="W",
        color="black",
        fontproperties={"size": 6},
    )
    save(fig, key)
S = np.full_like(A, np.nan)
iy = np.rint((lat + 90) / 0.05 - 0.5).astype(int)
ix = np.rint((lon + 180) / 0.05 - 0.5).astype(int)
meta = json.load(open(W / "ostdata.meta"))["metadata"]
ts = np.concatenate([decode(W / f"ost_time_{j}", meta, "time") for j in [0, 1]])[:16344]
idx = pd.to_datetime(ts, unit="s", origin="1981-01-01").normalize().get_indexer(dt)
assert min(idx) >= 14850
for j, k in set(zip(iy // 16, ix // 16)):
    p = W / f"ost_analysed_sst_5.{j}.{k}"
    if not p.exists():
        continue
    v = decode(p, meta, "analysed_sst")
    ok = (iy // 16 == j) & (ix // 16 == k)
    S[:, ok] = v[idx - 14850][:, iy[ok] % 16, ix[ok] % 16] - 273.15
good = np.isfinite(A + S)
print("triple", good.sum(), np.isfinite(A).sum())


def mean(f):
    n = good.sum(0)
    return np.nansum(np.where(good, f, np.nan), 0) / np.where(n >= 30, n, np.nan)


rows = [
    (k, mean(f), 8, 24, c, "inferno")
    for k, f in zip(["OISST", "AMSR2 night", "OSTIA sampled"], [O, A, S])
] + [
    ("Joint coverage", good.mean(0), 0, 0.8, "fraction"),
    ("OISST − AMSR2", mean(O - A), -2, 2, c),
    ("Loss shift", mean(2 * (E - T) * (O - A)), -1, 1, d),
]
save(
    group("C", "Triple support   /   2023–25   •   at least 30 days for means", rows)[
        0
    ],
    "C",
)
good = np.isfinite(A)
r = np.sqrt(mean((O - A) ** 2))
g = np.sqrt(mean((E - T) ** 2))
x, y = [mean((E - b) ** 2 - (T - b) ** 2) for b in [O, A]]
u = np.full((651, 3), np.nan)
for j in np.flatnonzero(np.isfinite(r)):
    args = (x[j], y[j], g[j], r[j])
    u[j] = [tie_radius(*args), *lens(*args, 0.55 * r[j], 0.55 * r[j])]
pd.DataFrame(
    dict(lat=lat, lon=lon, R=r, tie=u[:, 0], lower=u[:, 1], upper=u[:, 2])
).to_csv("logs/local_bounds.csv", index=False)
rows = [
    ("Feasibility", r / 2, 0, 2, c),
    ("Tie threshold", u[:, 0], 0, 2, c),
    ("Assumed budget", 0.55 * r, 0, 2, c),
    ("Width", u[:, 2] - u[:, 1], 0, 3, d),
    ("Lower endpoint", u[:, 1], -2, 2, d),
    ("Upper endpoint", u[:, 2], -2, 2, d),
]
save(
    group(
        "D", "Common RMS balls   /   0.55R scenario   •   no sampling correction", rows
    )[0],
    "D",
)
rows = []
for name in cfg["new"]:
    for mode in ["direct", "scaled", "local"]:
        f = np.load(W / f"cross_{name}_{mode}.npz")
        b = 30 if mode == "direct" else 0.6
        rows.append(
            (
                name + " · " + mode,
                f["D"].mean(0),
                -b,
                b,
                d,
                None,
                True,
                f["lon"],
                f["lat"],
            )
        )
save(
    group("G", "Ridge minus tree MSE   /   shared scales within columns", rows)[0], "G"
)
q = pd.read_csv("MONTE_CARLO_RESULTS.csv", keep_default_na=False)
keep = ["paired", "MCS2", "independent", "unequal", "joint", "null_O", "null_blend"]
fig, axes = layout("H", "Known-truth simulations   /   5,000 paths per row")
for j, k in enumerate(
    ["coverage", "wrong", "correct", "width", "abstain", "incompatible"]
):
    v = q.pivot(index="id", columns="method", values=k)[keep].astype(float)
    a = axes[j]
    panel(
        a,
        j,
        k.replace("wrong", "Wrong winner").title(),
        v.values,
        0,
        4 if k == "width" else 1,
        d if k == "width" else "fraction",
        "magma",
        False,
    )
    a.set_yticks(range(len(v)), v.index, fontsize=6)
    a.set_xticks(
        range(len(keep)),
        ["Pair", "MCS", "Ind", "Lens", "Joint", "O*", "Mix*"],
        rotation=45,
        fontsize=6,
    )
save(fig, "H")
