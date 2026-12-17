"""Fixed-budget archive masking. Day-wise outcomes share one ocean realization."""
import hashlib
import os
from pathlib import Path
import numpy as np
import pandas as pd

path = Path(os.environ["FORECAST_CACHE"])
print("cache_sha256", hashlib.sha256(path.read_bytes()).hexdigest())
z = np.load(path)
dates = pd.DatetimeIndex(z["dates"])
rng = np.random.default_rng(91026)
n = len(z["w"])
assert n == 651 and np.isclose(z["w"].sum(), 1)
budgets = np.array([1,16,49,96,192,325,n])
random = np.stack([rng.permutation(n) for _ in range(64)])
xy = np.column_stack([z["lon"] * np.cos(np.deg2rad(z["lat"])), z["lat"]])
# Use geographic coordinates only to spread observations.
space = []
dist = np.full(n, np.inf)
j = int(np.argmin(((xy-xy.mean(0))**2).sum(1)))
for _ in range(n):
    space.append(j)
    dist = np.minimum(dist, ((xy-xy[j])**2).sum(1))
    dist[j] = -1.
    j = int(np.argmax(dist))
rows = []
for day in np.flatnonzero(dates.year == 2025):
    a,b,y = (z[k][day].astype(float) for k in ("E","T","O"))
    assert np.isfinite(a+b+y).all() and ((y>=-3)&(y<=35)).all()
    q = -2*(a-b)*z["w"]
    mid = z["w"]*(a-b)*(a+b)+16*q
    lower,upper = mid-19*abs(q),mid+19*abs(q)
    point = mid+(y-16)*q
    target = point.sum()
    orders = {"random":random, "uniform":np.array([space]),
              "loss_sensitivity":np.argsort(-abs(q),kind="stable")[None,:]}
    for name,order in orders.items():
        for budget in np.r_[0,budgets[1:]]:
            idx = order[:,:budget]
            lo = lower.sum()+(point-lower)[idx].sum(1)
            hi = upper.sum()+(point-upper)[idx].sum(1)
            assert ((lo<=target+1e-10)&(hi>=target-1e-10)).all()
            sign = (lo>1e-10).astype(int)-(hi< -1e-10).astype(int)
            rows.append([dates[day].date(),name,budget,len(order),target,
                         (hi-lo).mean(),(sign!=0).mean(),
                         ((sign!=0)&(sign!=np.sign(target))).mean()])
out = pd.DataFrame(rows,columns="date strategy budget orders D width declared wrong".split())
out.to_csv("MULTI_DATE_REPLAY_RESULTS.csv",index=False)
out.groupby(["strategy","budget"])[["width","declared","wrong"]].mean().to_csv("REPLAY_SUMMARY.csv")
