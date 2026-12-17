"""Exact realized oracle under a deterministic temperature box and integer prices."""
import os
from pathlib import Path
import numpy as np
import pandas as pd

z = np.load(Path(os.environ["PHASE9_CACHE"])/"fields.npz")
dates = pd.DatetimeIndex(z["dates"])
# Same heterogeneous schedule as the synthetic catalogue experiment.
price=np.where(np.arange(len(z["w"]))%5==0,2,1)
rows=[]
for t in np.flatnonzero(dates.year==2025):
    a,b,y=(z[key][t].astype(float) for key in ("E","T","O"))
    q=-2*z["w"]*(a-b)
    c=z["w"]*(a-b)*(a+b)
    actual=c+q*y
    L=c+np.minimum(-3*q,35*q)
    U=c+np.maximum(-3*q,35*q)
    target=actual.sum()
    start=L.sum() if target>0 else -U.sum()
    gain=actual-L if target>0 else U-actual
    costs=np.full(price.sum()+1,-np.inf)
    costs[0]=0
    for weight,g in zip(price,gain):
        costs[weight:]=np.maximum(costs[weight:],costs[:-weight]+g)
    feasible=np.flatnonzero(start+costs>.1)
    min_cost=feasible[0] if feasible.size else np.nan
    unweighted=np.flatnonzero(start+np.sort(gain)[::-1].cumsum()>.1)
    count=unweighted[0]+1 if unweighted.size else np.nan
    rows.append([dates[t].date(),target,min_cost,count])
out=pd.DataFrame(rows,columns="date target exact_price exact_count".split())
prior=pd.read_csv("../phase_09b/REPLAY_DIAGNOSIS.csv.gz").query("rule=='original' and budget==325")
np.testing.assert_allclose(out.exact_count,prior.oracle_min,equal_nan=True)
assert ((out.exact_price>=out.exact_count)|out.exact_count.isna()).all()
out.to_csv("MINIMUM_COST_RESULTS.csv",index=False)
print(out.describe().to_string())
audit=pd.read_csv("../phase_09b/REPLAY_DIAGNOSIS.csv.gz")
print(audit.groupby(["rule","budget"]).agg(width=("width","mean"),declared=("declaration",lambda v:(v!=0).sum()),covered=("seasonal_full_coverage","sum")))
stress=pd.read_csv("../phase_09b/OSSE_POINT_RESULTS.csv")
print(stress.groupby(["shift","budget"])[["correct","wrong","coverage"]].mean())
