"""Keep contiguous calendar segments intact. Season counts fixed, no resampling across years."""

import numpy as np, pandas as pd
from pathlib import Path
from src.statistics.bootstrap_inference import draws, means
from src.statistics.ranking_reversal import reversal

L = Path(__file__).resolve().parents[1] / "logs"
df = pd.read_csv(L / "daily.csv", parse_dates=["date"]).set_index("date")
seed = 260218
rng = np.random.default_rng(seed)
out = []
for era, a, b in [("2023-25", "Tree", "EOF"), ("2026", "Selected", "RegionalAP")]:
    for h in [1, 7, 30]:
        z = df[(df.h == h) & ((df.index.year == 2026) == (era == "2026"))]
        for season, m in [("DJF", [12, 1, 2]), ("JJA", [6, 7, 8])]:
            s = z[z.index.month.isin(m)]
            for block in [10, 20]:
                seg = s.index.to_series().diff().dt.days.ne(1).cumsum()
                ix = np.hstack(
                    [
                        draws(len(v), block, 1999, int(rng.integers(2**31)))
                        + s.index.get_loc(v.index[0])
                        for _, v in s.groupby(seg)
                    ]
                )
                x = np.c_[s["O_" + b] - s["O_" + a], s["A_" + b] - s["A_" + a]]
                rep = means(x, ix)
                cov = np.cov(rep.T)
                mu = np.nanmean(x, axis=0)
                p = reversal(mu, cov)
                sim = rng.multivariate_normal(mu, cov, 25000)
                qq = np.quantile(rep, [0.025, 0.975], axis=0)
                out.append(
                    dict(
                        era=era,
                        h=h,
                        season=season,
                        seed=seed,
                        block=block,
                        segments=seg.max(),
                        O=mu[0],
                        A=mu[1],
                        Olo=qq[0, 0],
                        Ohi=qq[1, 0],
                        Alo=qq[0, 1],
                        Ahi=qq[1, 1],
                        frequency=(rep.prod(1) < 0).mean(),
                        gaussian=p,
                        gaussian_draws=(sim.prod(1) < 0).mean(),
                    )
                )
r = pd.DataFrame(out)
r.to_csv(L / "seasonal.csv", index=False)
print(r.query("h==30").round(4).to_string(index=False))
