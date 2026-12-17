import hashlib
import os
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import norm

root = Path(os.environ["PHASE9_CACHE"])
for file in ["fields.npz", "marine.npz"]:
    print(file, hashlib.sha256((root/file).read_bytes()).hexdigest())
z = np.load(root/"fields.npz")
dates = pd.DatetimeIndex(z["dates"])
w = z["w"]
rng = np.random.default_rng(902026)

def terms(a,b,y,weights):
    q = -2*weights*(a-b)
    center = weights*(a-b)*(a+b)
    return q,center,center+q*y

def box(q,c,l,u):
    return c+np.minimum(q*l,q*u),c+np.maximum(q*l,q*u)

rows=[]
for month in range(1,13):
    base=z["O"][(dates.year==2023)&(dates.month==month)]
    cal=z["O"][(dates.year==2024)&(dates.month==month)]
    mid=np.median(base,axis=0)
    scale=np.maximum(np.median(abs(base-mid),axis=0),.3)
    scores=np.max(abs(cal-mid)/scale,axis=1)
    radius=np.sort(scores)[min(len(scores)-1,int(np.ceil(.95*(len(scores)+1)))-1)]
    for t in np.flatnonzero((dates.year==2025)&(dates.month==month)):
        y=z["O"][t]
        q,c,x=terms(z["E"][t],z["T"][t],y,w)
        lo,hi=box(q,c,-3,35)
        # Oracle chooses the largest contribution to the relevant endpoint.
        increments=x-lo if x.sum()>0 else hi-x
        endpoint=lo.sum() if x.sum()>0 else -hi.sum()
        rank=np.sort(increments)[::-1]
        oracle=np.flatnonzero(endpoint+rank.cumsum()>.10)
        valid=((y>=mid-radius*scale)&(y<=mid+radius*scale))
        for strategy in ("original","seasonal"):
            l,u=(lo,hi) if strategy=="original" else box(q,c,mid-radius*scale,mid+radius*scale)
            order=np.argsort(-(u-l))
            for budget in (49,325):
                selected=order[:budget]
                remaining=np.ones(len(y),bool)
                remaining[selected]=False
                L=l[remaining].sum()+x[selected].sum()
                U=u[remaining].sum()+x[selected].sum()
                sign=int(L>.10)-int(U<-.10)
                rows.append([dates[t].date(),strategy,budget,x.sum(),U-L,valid.all(),L<=x.sum()<=U,sign,
                             int(oracle[0]+1) if len(oracle) else np.nan])
pd.DataFrame(rows,columns="date rule budget target width seasonal_full_coverage target_covered declaration oracle_min".split()).to_csv("REPLAY_DIAGNOSIS.csv",index=False)
m=np.load(root/"marine.npz")
wet=np.isfinite(m["temp"][24:36]).all(0)
lat0,lon0=np.mean(z["lat"]),np.mean(z["lon"])
def coords(lat,lon):
    return np.column_stack([111.2*lat,111.2*np.cos(np.deg2rad(lat0))*lon])
dist,ix=cKDTree(coords(m["Y"][wet],m["X"][wet])).query(coords(z["lat"],z["lon"]))
keep=dist<=10
ww=w[keep]/w[keep].sum()
R=5000
rows=[]
for month in range(1,13):
    t=np.flatnonzero((dates.year==2025)&(dates.month==month)&(dates.day==15))[0]
    y=m["temp"][23+month][wet][ix[keep]]
    q,c,x=terms(z["E"][t,keep],z["T"][t,keep],y,ww)
    n=len(y)
    r=norm.isf(.05/(2*n))*np.hypot(.35,.20)
    error=rng.normal(0,.35,(R,1))+rng.normal(0,.20,(R,n))
    fixed=np.argsort(-abs(q))
    random=np.argsort(rng.random((R,n)),axis=1)
    lo,hi=box(q,c,-3,35)
    for budget in (49,325,n):
        for name,order in (("random",random[:,:budget]),("leverage",np.broadcast_to(fixed[:budget],(R,budget)))):
            for shift in (0.,1.5):
                sample=(y+error+shift)[np.arange(R)[:,None],order]
                lower=np.maximum(sample-r,-3)
                upper=np.minimum(sample+r,35)
                bad=(lower>upper).any(1)
                L,U=box(q[order],c[order],lower,upper)
                a=lo.sum()+(L-lo[order]).sum(1)
                b=hi.sum()+(U-hi[order]).sum(1)
                sign=np.where(bad,0,(a>.10).astype(int)-(b<-.10).astype(int))
                target=x.sum()
                truth=int(target>.10)-int(target<-.10)
                correct=(sign!=0)&(sign==truth)
                wrong=(sign!=0)&~correct
                rows.append([month,n,budget,name,shift,target,r,correct.mean(),wrong.mean(),(sign==0).mean(),
                             ((a<=target)&(b>=target)&~bad).mean(),np.mean((b-a)[~bad]),
                             np.sqrt(wrong.mean()*(1-wrong.mean())/R)])
pd.DataFrame(rows,columns="month cells budget strategy shift target radius correct wrong abstain coverage width wrong_mcse".split()).to_csv("OSSE_POINT_RESULTS.csv",index=False)
