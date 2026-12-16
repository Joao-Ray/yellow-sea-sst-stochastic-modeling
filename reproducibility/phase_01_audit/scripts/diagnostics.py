from core import *
from src.evaluation.publication_stats import interval_score
from src.evaluation.bootstrap import skill_interval
from src.independent import paired_loss_interval
from statsmodels.stats.multitest import multipletests

q = np.load(cache / "cube.npz")
d = pd.DatetimeIndex(q["d"])
s = pd.Series(q["s"], index=d)
rows = []
for h in [1, 7, 30]:
    means = frozen_means(s, f, h)
    for key, pred in means.items():
        r = f["interval_radii"][f"{h}/{key}"]["radius_celsius"]
        for period, mask in [
            ("2023-2025", (d.year >= 2023) & (d.year <= 2025)),
            ("2026", d.year == 2026),
        ]:
            for season, months in dict(cfg["seasons"], all=range(1, 13)).items():
                use = mask & d.month.isin(months)
                if not use.any():
                    continue
                err = (s - pred)[use]
                miss = err.abs() > r
                runs = miss.groupby((~miss).cumsum()).sum()
                rows.append(
                    dict(
                        h=h,
                        model=key,
                        period=period,
                        season=season,
                        n=len(err),
                        radius=r,
                        coverage=1 - miss.mean(),
                        above=sum(err > r),
                        below=sum(err < -r),
                        longest=runs.max(),
                        score=np.mean(2 * r + 40 * np.maximum(abs(err) - r, 0)),
                        rmse=np.sqrt(np.mean(err**2)),
                    )
                )
pd.DataFrame(rows).to_csv(L / "intervals.csv", index=False)
t = pd.read_pickle(cache / "daily2026.pkl")
t = t[t.domain == "source"]
rows = []
for (ps, h), g in t.groupby(["passage", "h"]):
    x = g.pivot(index="date", columns="model", values="mse")
    for key in ["frozen_selected_projection", "grid_raw_persistence"]:
        for block in [30, 60]:
            rows.append(
                dict(
                    passage=ps,
                    h=h,
                    model=key,
                    **paired_loss_interval(
                        x[key],
                        x.frozen_anomaly_projection,
                        block,
                        read(H / "configs/independent.json"),
                    ),
                )
            )
pd.DataFrame(rows).to_csv(L / "sat_intervals.csv", index=False)
pred = np.load(cache / "grid.npz")
rows = []
for _, row in pd.read_csv(P / "submission/results/spatial_intervals.csv").iterrows():
    h = row.horizon_days
    if row.target == "full_grid_OISST":
        dates = d[d.year >= 2023]
        mask = dates.year == 2026 if "2026" in row.period else dates.year < 2026

        def loss(k):
            return pd.Series(
                (pred[f"{h}_{k}"].astype(float) - q["v"][d.year >= 2023]) ** 2 @ q["w"],
                index=dates,
            )[mask]

    else:
        frame = t[(t.passage == "descending") & (t.h == h)].pivot(
            index="date", columns="model", values="mse"
        )

        def loss(k):
            return frame[k]

    rows.append(
        paired_block_inference(
            loss("eof_ar_increments"),
            loss(row.baseline),
            row.bootstrap_block_days,
            1999,
            20261009,
        )
    )
old = pd.read_csv(P / "submission/results/spatial_intervals.csv")
pd.concat([old, pd.DataFrame(rows).add_prefix("new_")], axis=1).to_csv(
    L / "spatial_ci.csv", index=False
)
rows = []
for stage in [
    "submission",
    "confirmation",
    "destination_validation",
    "process_transfer",
]:
    path = (
        P
        / stage
        / "results"
        / (
            "forcing_inference.csv"
            if stage == "process_transfer"
            else "primary_inference.csv"
        )
    )
    tab = pd.read_csv(path)
    for block, x in tab.groupby("bootstrap_block_days"):
        p = x.p_bootstrap_two_sided
        val = multipletests(p, method="holm")[1]
        key = next(k for k in x if k.startswith("p_holm"))
        for (_, a), b in zip(x.iterrows(), val):
            rows.append(
                dict(
                    stage=stage,
                    block=block,
                    h=a.horizon_days,
                    case="/".join(
                        str(a[k])
                        for k in [
                            "target",
                            "model",
                            "baseline",
                            "domain",
                            "fitting",
                            "family",
                            "group",
                        ]
                        if k in a
                    ),
                    raw=a.p_bootstrap_two_sided,
                    reported=a[key],
                    recomputed=b,
                    difference=b - a[key],
                    size=len(x),
                )
            )
pd.DataFrame(rows).to_csv(L / "holm.csv", index=False)
z = []
for path in P.rglob("*.csv"):
    x = pd.read_csv(path)
    if any(("ci_lower" in k or "coverage" in k or "interval" in k) for k in x):
        z.append(
            [
                str(path.relative_to(H)),
                len(x),
                ";".join(x.columns),
                (
                    int((x.skill_ci_lower > x.skill_ci_upper).sum())
                    if "skill_ci_lower" in x
                    else None
                ),
            ]
        )
pd.DataFrame(z, columns=["source", "n", "fields", "reversed_skill_CI"]).to_csv(
    L / "interval_index.csv", index=False
)
