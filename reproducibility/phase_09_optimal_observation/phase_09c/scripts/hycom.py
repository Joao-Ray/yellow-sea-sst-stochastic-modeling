"""Date-matched surface-only observing simulation with delayed measurements."""
import hashlib
import os
from pathlib import Path
import netCDF4 as nc
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.optimize import linprog
from scipy.stats import norm

root=Path(os.environ["PHASE9_CACHE"])
source=root/"phase09c-cache/hycom_surface.nc"
print(hashlib.sha256(source.read_bytes()).hexdigest())
z=np.load(root/"fields.npz")
with nc.Dataset(source) as d:
    assert d["water_temp"].units=="degC" and d["depth"][0]==0
    t=d["time"][:]
    dates=pd.DatetimeIndex(pd.to_datetime(t,origin="2000-01-01",unit="h"))
    s=np.ma.filled(d["water_temp"][:,0],np.nan)
    y,x=np.meshgrid(d["lat"][:],d["lon"][:],indexing="ij")
assert np.array_equal(dates,pd.date_range("2024-08-12",periods=8))
def xy(lat,lon):
    return np.column_stack((lat*111.2,lon*90))
wet=np.isfinite(s).all(0)
dist,idx=cKDTree(xy(y[wet],x[wet])).query(xy(z["lat"],z["lon"]))
keep=(dist<10)&(z["lat"]>=35.1)&(z["lat"]<=36.9)&(z["lon"]>=122.1)&(z["lon"]<=123.9)
loc=xy(z["lat"][keep],z["lon"][keep])
distance=np.linalg.norm(loc[:,None]-loc[None,:],axis=2)
Y=s[:,wet][:,idx[keep]]
w=z["w"][keep]/z["w"][keep].sum()
a,b=[z[k][pd.DatetimeIndex(z["dates"]).get_indexer(dates)][:,keep] for k in ("E","T")]
q=-2*(a-b)*w
c=((a-b)*(a+b)*w).sum(1)
rng=np.random.default_rng(902618)
rows=[]
n=len(loc)
for rep in range(32):
    bias=rng.normal(0,.25)
    for method in ("random","leverage"):
        mobile=n//2
        for t,date in enumerate(dates):
            # A two-day delay means the first ship observation is unavailable to this day's 24-hour deadline.
            candidates={"buoy":0,"satellite":n//2,"mobile":mobile,"ship":n-1}
            curr=mobile
            reachable=np.flatnonzero(distance[curr]<=20)
            if method=="leverage":
                mobile=reachable[abs(q[t,reachable]).argmax()]
            else:
                mobile=reachable[int(rng.random()*len(reachable))]
            candidates["mobile"]=mobile
            H=[];v=[]
            cost=0
            for j,(kind,i) in enumerate(candidates.items()):
                cost+=(1,2,3,4)[j]
                if kind=="ship" or np.random.default_rng(902618+1000*rep+10*t+j).random()<.1:
                    continue
                h=np.zeros(n)
                ids=np.flatnonzero(distance[i]<=24) if kind=="satellite" else [i]
                h[ids]=1/len(ids)
                err=np.random.default_rng(902619+1000*rep+10*t+j).normal(0,.2)
                H.append(h);v.append(h@Y[t]+bias+err)
            H=np.asarray(H).reshape(-1,n);v=np.asarray(v)
            rad=norm.isf(.05/(2*8*4))*np.hypot(.25,.2)
            A=np.concatenate([H,-H]);rhs=np.r_[v+rad,rad-v]
            fit=[linprog(sign*q[t],A_ub=A,b_ub=rhs,bounds=(-3,35),method="highs") for sign in (1,-1)]
            target=c[t]+q[t]@Y[t]
            lo,hi=(c[t]+fit[0].fun,c[t]-fit[1].fun) if all(f.success for f in fit) else (np.nan,np.nan)
            decision=int(lo>.1)-int(hi<-.1)
            truth=int(target>.1)-int(target<-.1)
            rows.append([date.date(),rep,method,n,len(v),cost,target,lo,hi,decision,decision!=0 and truth!=decision,lo<=target<=hi])
pd.DataFrame(rows,columns="date path strategy cells readings cost target lower upper decision wrong covered".split()).to_csv("OSSE_RESULTS.csv",index=False)
