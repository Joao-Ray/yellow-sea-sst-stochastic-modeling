"""Recheck historical result pointers and Gaussian identities."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.special import ndtr

p=Path("../phase_08_sequential_observation/results")
h=pd.read_csv("../equal_observation_budget/results/budget_curves.csv")
print(h.query("design=='platform' and deleted_block==-1 and mode=='box' and spend_total==49")[["strategy","width","uncertain_cases"]].to_string(index=False))
print(pd.read_csv(p/"proxy_crossed_assumptions.csv").query("budget==49").to_string(index=False))
print(pd.read_csv(p/"physical_feasibility.csv").query("radius=='max_plus_point25' and season=='all'").groupby("region").violating_days.sum())
e=json.loads((p/"exact_design.json").read_text())
print({k:str(v)[:100] for k,v in e.items() if 'adaptive' in k or 'fixed' in k})
rng=np.random.default_rng(91027)
rows=[]
for rho in (0.,.5,.9,.98):
    s=np.array([[1,rho],[rho,1]])
    delta=np.array([1.,0.])
    v=np.linalg.solve(s,delta)
    j=delta@v/2
    sequential=0.5+rho**2/(2*(1-rho**2))
    assert np.isclose(j,sequential)
    for sign in (-1,1):
        vals=rng.multivariate_normal(sign*delta/2,s,10000)@v
        risk=(sign*vals<0).mean()
        rows.append([rho,sign,j,risk,ndtr(-np.sqrt(j/2)),np.sqrt(risk*(1-risk)/10000)])
pd.DataFrame(rows,columns="rho sign joint_kl error theoretical_error mc_se".split()).to_csv("GAUSSIAN_CHECK.csv",index=False)
