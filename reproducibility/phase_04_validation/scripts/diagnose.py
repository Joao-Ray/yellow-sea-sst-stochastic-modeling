from transfer import *
from scipy.ndimage import uniform_filter1d
from scipy.stats import norm
import gsw

P = Path("../phase_03_empirical")
z = dict(np.load(W / "fields.npz"))
globals().update(z)
dt = pd.DatetimeIndex(dates)


def diag():
    x = pd.read_csv(P / "PARTIAL_IDENTIFICATION_RESULTS.csv")
    res = []
    for a in x.itertuples():
        r = a.ratio * a.R
        if a.ratio < 0.5:
            lo = hi = np.nan
        else:
            lo, hi = lens(a.D_O, a.D_A, a.G, a.R, r, r)
        res.append([lo, hi])
    x[["lo4", "hi4"]] = res
    x["slack"] = x.r_tie - x.r_min
    x["outer_excludes"] = (x.outer_lo > 0) | (x.outer_hi < 0)
    x.to_csv("PARTIAL_IDENTIFICATION_VALIDATION.csv", index=False)
    print(
        "lens diff",
        abs(x.lo4 - x.lens_lo).max(),
        x.slack.median(),
        x.outer_excludes.sum(),
    )
    q = (
        pd.read_csv(P / "logs/spatial_cv.csv")
        .query("target=='all'")
        .pivot(
            index=["mode", "field", "season", "fold"], columns="model", values="rmse"
        )
    )
    q["mix_gain"] = q.exp - q.mix
    q["wins"] = q.mix_gain > 0
    q.to_csv("logs/cv.csv")
    print(q.groupby(level=0).mean().round(4))
    rows = []
    for rho in [0, 0.3, 0.7, 1]:
        for efficiency in [1, 0.8]:
            sd = (
                5.336634876615521
                / np.sqrt(1095)
                * np.sqrt((1 + 2 * rho) / 3)
                * efficiency
            )
            for d in [0.05, 0.1, 0.2, 0.3, 0.5]:
                rows.append(
                    [
                        rho,
                        efficiency,
                        d,
                        sd,
                        norm.cdf(-1.96 - d / sd) + norm.sf(1.96 - d / sd),
                        norm.sf((0.1 - d) / sd + 1.96),
                    ]
                )
    pd.DataFrame(
        rows, columns="rho sd_ratio effect se reject clear_positive".split()
    ).to_csv("logs/power.csv", index=False)
    ok = np.isfinite(A)
    g = E - T
    d = (E - A) ** 2 - (T - A) ** 2
    obs = np.nansum(w * d) / len(dt)
    miss = ~ok

    def avg(a):
        return np.sum(w * a) / len(dt)

    rows = []
    for l, u in [(-3, 35), (-2, 32)]:
        mid = obs + avg(miss * g * (E + T - l - u))
        r = avg(miss * abs(g) * (u - l))
        rows.append(
            [
                l,
                u,
                obs,
                mid - r,
                mid + r,
                2 * r,
                2 * avg((~ok.any(0)) * abs(g) * (u - l)),
            ]
        )
    print("missing", rows)
    pd.DataFrame(
        rows, columns="l u observed_contribution lo hi width never_width".split()
    ).to_csv("logs/missing.csv", index=False)
    f = np.load(data / "processed/destination_validation/locked_forecasts.npz")
    m2 = f["fixed_mask"]
    a = np.full((1096, 230), np.nan)
    for i, t in enumerate(dt):
        with np.load(data / "raw/confirmation" / f"amsr2-{t.date()}.npz") as b:
            s, h = [b[k][1, m2] for k in ["SST", "time"]]
            v = (s >= -3) & (s <= 35) & (h >= 0) & (h < 24)
            for k in ["land", "coast", "sea_ice", "noobs"]:
                v &= b[k + "_mask"][1, m2] == 0
            if v.sum() >= 20:
                a[i, v] = s[v]
    B, C = [f[k][:1096] for k in ["h30__grid_source_ar1", "h30__grid_local_ar1"]]
    east = evaluate(
        "EastChina",
        "historical_AR",
        f["analysis"][:1096],
        a,
        B,
        C,
        f["lat"],
        f["lon"],
        dt,
    )
    pd.DataFrame(east).to_csv("logs/east.csv", index=False)
    print(east[6])


def climate():
    hist = []
    for y in range(1991, 2023):
        d, la, lo, b = read(W / f"hist{y}.nc")
        assert np.array_equal(d, pd.date_range(str(y), f"{y}-12-31"))
        hist.append(
            b[
                :,
                np.abs(la[:, None] - lat).argmin(0),
                np.abs(lo[:, None] - lon).argmin(0),
            ]
        )
    h = np.vstack(hist)
    assert np.isfinite(h).all()
    hd = pd.date_range("1991", "2022-12-31")

    def day(d):
        return pd.to_datetime("2000-" + d.strftime("%m-%d")).day_of_year.to_numpy() - 1

    ids = day(hd)
    base = hd.year <= 2020
    out = []
    for k in range(366):
        x = h[base & (abs((ids - k + 183) % 366 - 183) <= 5)]
        out.append([x.mean(0), *np.quantile(x, [0.1, 0.9], axis=0)])
    clim = uniform_filter1d(np.array(out), 31, axis=0, mode="wrap")
    mu, lo, hi = clim[day(dt)].transpose(1, 0, 2)
    np.savez(W / "clim.npz", mu=mu)
    err = abs(T - O)
    D = (E - O) ** 2 - err**2
    events = []
    groups = {"all": np.isfinite(O), "summer": dt.month.to_numpy()[:, None] // 3 == 2}
    for name, hot in [("warm", O > hi), ("cold", O < lo)]:
        mask = np.zeros_like(hot)
        for j in range(len(lat)):
            pairs = np.flatnonzero(np.diff(np.r_[False, hot[:, j], False])).reshape(
                -1, 2
            )
            seq = []
            for s, e in pairs:
                if e - s < 5:
                    continue
                if seq and s - seq[-1][1] <= 2:
                    seq[-1][1] = e
                else:
                    seq.append([s, e])
            for s, e in seq:
                mask[s:e, j] = True
                events.append(
                    [
                        name,
                        e - s,
                        np.max(abs(O[s:e, j] - mu[s:e, j])),
                        s == 0 or e == len(dt),
                    ]
                )
        groups[name] = mask
    pd.DataFrame(events, columns=["event", "duration", "peak", "censored"]).to_csv(
        W / "events.csv", index=False
    )
    print(
        pd.read_csv(W / "events.csv")
        .groupby("event")
        .duration.agg(["size", "mean", "max"])
    )
    rows = []
    for name, mask in groups.items():
        for rule in ["annual", "season"]:
            for y in [2024, 2025]:
                for season in range(4):
                    tar = (dt.year == y) & (dt.month % 12 // 3 == season)
                    train = (dt.year == 2023) & (
                        (dt.month % 12 // 3 == season) if rule == "season" else True
                    )
                    rad = np.quantile(err[train], 0.95, axis=0, method="higher")
                    sel = mask & tar[:, None] & np.isfinite(O)
                    if sel.sum():
                        rows.append(
                            [
                                name,
                                rule,
                                y,
                                season,
                                sel.sum(),
                                (err <= rad)[sel].mean(),
                                np.broadcast_to(2 * rad, O.shape)[sel].mean(),
                                D[sel].mean(),
                                np.nanmean(abs(A - O)[sel]),
                            ]
                        )
    q = pd.DataFrame(
        rows, columns="event rule year season n coverage width D gap".split()
    )
    q.to_csv("logs/events.csv", index=False)
    for k, g in q.groupby(["event", "rule"]):
        print(k, np.average(g[["coverage", "width", "D"]], weights=g.n, axis=0))
    pd.read_csv(W / "events.csv").groupby("event").agg(
        {
            "duration": ["size", "mean", "max"],
            "peak": ["mean", "max"],
            "censored": "sum",
        }
    ).to_csv("logs/event_summary.csv")


def marine():
    meta = json.load(open(W / "cmpdata.meta"))["metadata"]

    def coord(k):
        return np.concatenate(
            [decode(p, meta, k) for p in sorted(W.glob("cmp_" + k + "_*"))]
        )[: meta[k + "/.zarray"]["shape"][0]]

    times = pd.to_datetime(coord("time"), unit="h", origin="1950-01-01")
    idx = np.flatnonzero((times.year >= 2023) & (times.year <= 2025))
    assert len(idx) == 36
    y, x = coord("latitude"), coord("longitude")
    iy = np.where((y >= 33) & (y <= 41.5))[0]
    ix = np.where((x >= 117) & (x <= 127))[0]
    yy, xx = np.meshgrid(iy, ix, indexing="ij")
    print("depth", coord("elevation")[[35, 49]])

    def layer(k, j=None):
        out = np.full((36, *yy.shape), np.nan)
        for a, b in set(zip((yy // 64).ravel(), (xx // 64).ravel())):
            p = W / (
                "cmp_"
                + k
                + "_5."
                + ("" if j is None else str(j // 2) + ".")
                + f"{a}.{b}"
            )
            if not p.exists():
                continue
            v = decode(p, meta, k)[idx % 68]
            if j is not None:
                v = v[:, j % 2]
            ok = (yy // 64 == a) & (xx // 64 == b)
            out[:, ok] = v[:, yy[ok] % 64, xx[ok] % 64]
        return out

    Y = y[yy]
    X = x[xx]
    temp = layer("thetao", 49)
    sub = layer("thetao", 35)
    u = layer("uo", 49)
    v = layer("vo", 49)
    M = layer("mlotst")
    bottom = layer("bottomT")

    def dens(t, j):
        s = layer("so", j)
        sa = gsw.SA_from_SP(s, gsw.p_from_z(coord("elevation")[j], Y), X, Y)
        return gsw.sigma0(sa, gsw.CT_from_pt(sa, t))

    dr = dens(sub, 35) - dens(temp, 49)
    dy, dx = np.gradient(temp, axis=(1, 2))
    dx /= 111.2 / 12 * np.cos(np.deg2rad(Y))
    dy /= 111.2 / 12
    adv = -86.4 * (u * dx + v * dy)
    grad = np.hypot(dx, dy)
    np.savez(
        W / "marine.npz",
        Y=Y,
        X=X,
        temp=temp,
        sub=sub,
        dr=dr,
        u=u,
        v=v,
        M=M,
        adv=adv,
        grad=grad,
        bottom=bottom,
    )
    rows = []
    for j in range(36):
        i = np.abs(y[iy, None] - lat).argmin(0)
        k = np.abs(x[ix, None] - lon).argmin(0)
        sel = (dt.year - 2023) * 12 + dt.month - 1 == j
        for label, h in [
            ("gradient", grad),
            ("MLD", M),
            ("advection", abs(adv)),
            ("density", dr),
        ]:
            a = h[j, i, k]
            med = np.nanmedian(a)
            for flag in [0, 1]:
                ii = np.isfinite(a) & ((a > med) == flag)

                def extract(b):
                    return b[sel][:, ii]

                rows.append(
                    [
                        j,
                        label,
                        flag,
                        ii.sum(),
                        np.nanmean(a[ii]),
                        np.nanmean(extract(abs(A - O))),
                        np.nanmean(extract((E - O) ** 2 - (T - O) ** 2)),
                        np.nanmean(abs(np.diff(extract(O), axis=0))),
                    ]
                )
    q = pd.DataFrame(rows, columns="month field high cells mean gap D response".split())
    q.to_csv("logs/physics.csv", index=False)
    print(q.groupby(["field", "high"]).mean().round(4))


if __name__ == "__main__":
    diag()
    climate()
    marine()
