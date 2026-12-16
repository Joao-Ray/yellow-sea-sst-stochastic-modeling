from pathlib import Path
import pandas as pd, numpy as np
from src.statistics.partial_identification import (
    outer_interval,
    dual_budget,
    tie_radius,
)
from src.statistics.bootstrap_inference import draws, means
from src.statistics.hypothesis_tests import bands

L = Path(__file__).resolve().parents[1] / "logs"
z = pd.read_csv(L / "daily.csv", parse_dates=["date"])
rows = []
for h in [1, 7, 30]:
    for era in ["2023-25", "2026"]:
        x = z[(z.h == h) & ((z.date.dt.year == 2026) == (era == "2026"))]
        for a, b in [("Selected", "RegionalAP"), ("Tree", "EOF"), ("Tree", "AP")]:
            X = np.c_[
                x["O_" + b] - x["O_" + a],
                x["A_" + b] - x["A_" + a],
                x["g2_" + a + b],
                x.r2,
            ]
            point = np.nanmean(X, axis=0)
            d, e, g, r = point
            G, R = np.sqrt(g), np.sqrt(r)
            lo, hi = dual_budget([d, e], [[0, R], [R, 0]], G)
            exact = tie_radius(d, e, G, R)
            assert lo - 1e-9 <= exact**2 <= hi + 1e-9 and hi - lo < 1e-5
            for block in [30, 60]:
                s = means(X, draws(len(x), block, 1999, 260216))
                l, u, c = bands(point, s)
                for budget in [0.8, 0.9, 1.0, 1.05, 1.1, 1.2, 1.5, 2.0]:
                    L0, U0 = outer_interval(l, u, budget, budget)
                    status = (
                        "conflict"
                        if np.isnan(L0)
                        else "A" if L0 > 0 else "B" if U0 < 0 else "undecided"
                    )
                    rows.append(
                        dict(
                            era=era,
                            h=h,
                            pair=a + b,
                            block=block,
                            r=budget,
                            critical=c,
                            r_min=R / 2,
                            r_tie=exact,
                            dual_gap=hi - lo,
                            lower=L0,
                            upper=U0,
                            status=status,
                        )
                    )
out = pd.DataFrame(rows)
out.to_csv(L / "outer.csv", index=False)
print(out.status.value_counts(), out.dual_gap.max())
print(
    out.query(
        'era=="2026" and h==30 and pair=="SelectedRegionalAP" and block==30'
    ).to_string(index=False)
)
