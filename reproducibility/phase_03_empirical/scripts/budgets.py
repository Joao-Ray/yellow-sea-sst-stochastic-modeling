from base import *
from src.statistics.partial_identification import (
    lens,
    tie_radius,
    outer_interval,
    dual_budget,
)
from src.statistics.bootstrap_inference import draws

dd = pd.read_csv(B / "logs/daily.csv")
rows = []
multi = []
ost = np.load(P / "environment.npz")["ost"]


def verdict(a, b):
    return (
        "incompatible"
        if not np.isfinite(a + b) or a > b
        else "first" if a > 0 else "second" if b < 0 else "unresolved"
    )


for label, use in [("dev", dev), ("2026", ~dev)]:
    n = sum(use)
    I = draws(n, 60, 1999, 3103)
    counts = np.array([np.bincount(i, minlength=n) for i in I], float)
    for lead in leads:
        f = forecasts(lead)
        a, b = f["Tree"], f["EOF"]
        good = np.isfinite(ost) & mask & use[:, None]
        good[good.sum(1) < 20] = False
        wt = good * w
        wt /= np.maximum(1e-10, wt.sum(1))[:, None]

        def E(x):
            return np.nanmean(daily(x, wt))

        Y = [O, S, ost]
        G = np.sqrt(E((a - b) ** 2))
        ds = [E((b - y) ** 2 - (a - y) ** 2) for y in Y]
        dist = np.sqrt([[E((y - z) ** 2) for y in Y] for z in Y])
        record = dict(
            era=label,
            h=lead,
            n=sum(good.any(1)),
            O=ds[0],
            A=ds[1],
            OSTIA=ds[2],
            G=G,
            OA=dist[0, 1],
            OS=dist[0, 2],
            AS=dist[1, 2],
        )
        for k in [2, 3]:
            for tie in [True, False]:
                l, u = np.sqrt(dual_budget(ds[:k], dist[:k, :k], G, tie))
                key = ("tie" if tie else "min") + str(k)
                record[key] = l
                record[key + "_hi"] = u
        multi.append(record)
        d = dd[dd.h == lead].iloc[np.where(use)[0]]
        for first, second in [("Tree", "EOF"), ("Selected", "RegionalAP")]:
            pair = first + second
            raw = np.array(
                [d[p + "_" + k] for p in ["O", "A"] for k in [second, first]]
            ).T
            data = np.c_[
                raw[:, 0] - raw[:, 1], raw[:, 2] - raw[:, 3], d["g2_" + pair], d.r2
            ]
            for name, idx in [
                ("all", ok[use]),
                ("low", cover[use] < 0.35),
                ("high", cover[use] >= 0.35),
            ] + [(s, seas[use] == s) for s in np.unique(seas[use])]:
                idx = idx & np.isfinite(data).all(1)
                m = data[idx].mean(0)
                x, y = m[:2]
                G, r = np.sqrt(m[2:])
                rms = np.sqrt(raw[idx].mean(0))
                count = counts[:, idx]
                count = count[count.sum(1) > 0]
                rep = (count @ data[idx]) / count.sum(1)[:, None]
                sd = rep.std(0)
                radius = sd * np.quantile(
                    np.max(abs(rep - m) / np.maximum(sd, 1e-14), 1), 0.95
                )
                for k in [0.45, 0.5, 0.501, 0.51, 0.55, 0.60, 0.75, 1.0]:
                    gap = 2 * G * r * k
                    budget = r * k
                    ranges = dict(
                        CS=(x - gap, x + gap),
                        intersection=(max(x, y) - gap, min(x, y) + gap),
                        lens=(
                            lens(x, y, G, r, budget, budget)
                            if k >= 0.5
                            else (np.nan, np.nan)
                        ),
                        outer=(
                            outer_interval(
                                m - radius,
                                m + radius,
                                *([k * np.sqrt((m + radius)[3])] * 2)
                            )
                            if k >= 0.5
                            else (np.nan, np.nan)
                        ),
                    )
                    row = dict(
                        era=label,
                        h=lead,
                        pair=pair,
                        group=name,
                        n=sum(idx),
                        draws=len(count),
                        ratio=k,
                        R=r,
                        G=G,
                        r_min=r / 2,
                        r_tie=tie_radius(x, y, G, r),
                        D_O=x,
                        D_A=y,
                        point_O=verdict(x, x),
                        point_A=verdict(y, y),
                        RMSE_O_second=rms[0],
                        RMSE_O_first=rms[1],
                        RMSE_A_second=rms[2],
                        RMSE_A_first=rms[3],
                        projection=(y - x) / (2 * G),
                    )
                    for method, (lo, hi) in ranges.items():
                        row[method] = verdict(lo, hi)
                        row[method + "_width"] = hi - lo if hi >= lo else np.nan
                        row[method + "_lo"] = lo
                        row[method + "_hi"] = hi
                    rows.append(row)
save(rows, "PARTIAL_IDENTIFICATION_RESULTS")
save(multi, "three")
table = pd.DataFrame(rows)
print(table.groupby("ratio").lens.value_counts(), table.outer.value_counts())
maps = []
a, b = [forecasts(30)[k] for k in ("Tree", "EOF")]
for j in range(len(w)):
    idx = dev & mask[:, j]
    if idx.sum() < 30:
        continue

    def mse(y):
        return ((b[idx, j] - y[idx, j]) ** 2 - (a[idx, j] - y[idx, j]) ** 2).mean()

    x, y = mse(O), mse(S)
    G, r = [np.sqrt((z[idx, j] ** 2).mean()) for z in [a - b, O - S]]
    maps.append(
        dict(
            lat=lat[j],
            lon=lon[j],
            n=sum(idx),
            D_O=x,
            D_A=y,
            R=r,
            r_min=r / 2,
            r_tie=tie_radius(x, y, G, r),
        )
    )
save(maps, "radii")
