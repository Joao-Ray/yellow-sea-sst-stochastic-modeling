from base import *
from src.statistics.bootstrap_inference import draws
from scipy.stats import rankdata

env = np.load(P / "environment.npz")
T = env["ost"]
rows = []
products = []
grid = []


def per_month(f, yy, weights, h, product):
    a = np.array([p - yy for p in f.values()])
    x = np.stack(
        [np.array([daily(t, weights) for t in [e**2, abs(e), e]]) for e in a], axis=2
    )
    for month in range(1, 13):
        y = dev & (dates.month == month)
        valid = y & np.isfinite(x[0, :, 0])
        assert np.isfinite(x[:, valid, :]).all()
        mse, mae, bias = x[:, valid, :].mean(1)
        rank = rankdata(mse)
        # Keep calendar gaps and fixed calendar-year strata
        ix = np.hstack(
            [
                np.flatnonzero(y & (dates.year == yr))[
                    draws(sum(y & (dates.year == yr)), 10, 999, 35210 + yr + month * 5)
                ]
                for yr in [2023, 2024, 2025]
            ]
        )
        loss = np.nanmean(x[0, ix, :], 1)
        rp = rankdata(loss, axis=1)
        for j, k in enumerate(mods):
            contrast = x[0, valid, 3] - x[0, valid, j]
            boot = loss[:, 3] - loss[:, j]
            effective = (
                contrast.var(ddof=1) / boot.var(ddof=1) if boot.var() > 0 else np.nan
            )
            rows.append(
                dict(
                    h=h,
                    month=month,
                    product=product,
                    model=k,
                    days=valid.sum(),
                    calendar=y.sum(),
                    mean_area_all=(np.isfinite(yy[y]) @ w).mean(),
                    mean_area_valid=(np.isfinite(yy[valid]) @ w).mean(),
                    rmse=mse[j] ** 0.5,
                    mae=mae[j],
                    bias=bias[j],
                    skill_AP=100 * (1 - np.sqrt(mse[j] / mse[1])),
                    D_vs_EOF=contrast.mean(),
                    lo=np.quantile(boot, 0.025),
                    hi=np.quantile(boot, 0.975),
                    rank=rank[j],
                    rank_lo=np.quantile(rp[:, j], 0.025),
                    rank_hi=np.quantile(rp[:, j], 0.975),
                    effective_days=effective,
                    status="descriptive",
                )
            )


for h in leads:
    f = forecasts(h)
    for product, obs in [
        ("O_full", O),
        ("O_match", np.where(mask, O, np.nan)),
        ("A", S),
        ("OSTIA", np.where(mask, T, np.nan)),
    ]:
        wt = w * np.isfinite(obs)
        wt /= np.where(wt.sum(1) > 0, wt.sum(1), 1)[:, None]
        per_month(f, obs, wt, h, product)
        for k, p in f.items():
            e = p - obs
            for era, keep in [("2023-25", dev), ("2026", ~dev)]:
                mse = daily(e**2, wt)[keep]
                products.append(
                    dict(
                        era=era,
                        h=h,
                        product=product,
                        model=k,
                        n=np.isfinite(mse).sum(),
                        rmse=np.sqrt(np.nanmean(mse)),
                        mae=np.nanmean(daily(abs(e), wt)[keep]),
                        bias=np.nanmean(daily(e, wt)[keep]),
                    )
                )
            counts = np.isfinite(e[dev]).sum(0)
            grid.append(
                pd.DataFrame(
                    dict(
                        lat=lat,
                        lon=lon,
                        h=h,
                        product=product,
                        model=k,
                        n=counts,
                        rmse=np.sqrt(
                            np.nansum(e[dev] ** 2, 0) / np.where(counts, counts, np.nan)
                        ),
                    )
                )
            )
out = pd.DataFrame(rows)
out["rank_change_vs_O"] = out["rank"] - out.where(out["product"] == "O_match")[
    "rank"
].groupby([out[k] for k in ["h", "month", "model"]]).transform("max")
save(out, "MONTHLY_RANKING_RESULTS")
save(products, "product")
save(pd.concat(grid), "grid_scores")
