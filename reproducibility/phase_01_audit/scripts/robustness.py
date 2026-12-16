import numpy as np, pandas as pd


def check(obs, pos, pred, domain):
    data = obs[["platform_type", "platform_id", "date"]].copy()
    keys = (
        ["grid_anomaly_persistence", "eof_extra_trees"]
        if domain == "source"
        else ["grid_source_ar1", "anomaly_ridge", "anomaly_trees"]
    )
    for k in keys:
        data[k] = (pred[30, k][pos, obs.cell].astype(float) - obs.temp.values) ** 2
    day = (
        data.groupby(["date", "platform_type", "platform_id"])[keys]
        .mean()
        .reset_index()
    )
    weight = 1 / day.groupby("date").date.transform("size") / day.date.nunique()
    print(
        domain,
        "night top3",
        weight.groupby([day.platform_type, day.platform_id]).sum().nlargest(3).sum(),
        "annual",
        day.groupby(day.date.dt.year).date.nunique().to_list(),
    )
    for group in [["platform_type", "platform_id"], ["platform_type"]]:
        cases = []
        for _, g in day.groupby(group):
            rmse = np.sqrt(day.drop(g.index).groupby("date")[keys].mean().mean())
            cases.append(100 * (1 - rmse / rmse.iloc[0]))
        a = pd.DataFrame(cases)
        print(domain, group, len(a), a.min().to_dict(), a.max().to_dict())
