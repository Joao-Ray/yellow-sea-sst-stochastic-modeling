import os
from pathlib import Path
from functools import lru_cache
from itertools import product
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import beta

def exact(cost, tests, label):
    @lru_cache(None)
    def solve(s, available):
        if len(set(label[list(s)]))==1:
            return 0,None
        best=(float("inf"),None)
        for j in available:
            groups=[tuple(i for i in s if tests[i,j]==v) for v in set(tests[list(s),j])]
            if len(groups)<2:
                continue
            worst=max(solve(g,tuple(i for i in available if i!=j))[0] for g in groups)
            if cost[j]+worst < best[0]:
                best=cost[j]+worst,j
        return best
    return solve(tuple(range(len(label))),tuple(range(len(cost))))

M=Path(os.environ["PHASE9_CACHE"])
z=np.load(M/"fields.npz")
dates=pd.DatetimeIndex(z["dates"])
w=z["w"]
idx=dates.get_loc("2024-08-15")
a,b=z["E"][idx],z["T"][idx]
q=-2*w*(a-b)
constant=np.sum(w*(a-b)*(a+b))
dev=np.flatnonzero(dates.year==2023)
ids=dev[np.argsort(abs(dates[dev].day_of_year.to_numpy()-228))[:16]]
states=np.repeat(z["O"][ids].astype(float),3,axis=0)
offset=np.tile([-.5,0.,.5],16)
mu=states+offset[:,None]
# Synthetic contrast balancing. Existing 2023 anomalies retain their spatial structure.
wanted=np.resize(np.array([-.35,-.20,0.,.20,.35]),16).repeat(3)
states+=((wanted-constant-states@q)/(q@q))[:,None]*q
mu=states+offset[:,None]
target=constant+states@q
label=(target>.1).astype(int)-(target<-.1).astype(int)
rng=np.random.default_rng(908103)
R=5000
true=rng.integers(len(mu),size=R)
tape=rng.normal(0,.25,(R,len(q)))
cost=np.where(np.arange(len(q))%5==0,2,1)
action_order=np.argsort(-abs(q)/cost)
states4=np.array(list(product((0,1),repeat=3)))
labels=states4[np.arange(8),np.where(states4[:,0]==0,1,2)]
print("exact noiseless",exact([1,2,3,7],np.column_stack([states4,labels]),labels))
rows=[]
for shift in (0.,1.5):
    for adaptive in (False,True):
        # Different simulation paths may make different choices; true state is used only for generating observations.
        ll=np.zeros((R,len(mu)))
        active=np.ones_like(ll,bool)
        used=np.zeros((R,len(q)),bool)
        paid=np.zeros(R,int)
        decided=np.zeros(R,int)
        stopped=np.zeros(R,bool)
        for step in range(32):
            run=np.flatnonzero(~stopped)
            if not len(run):
                break
            available=~used[run]&(paid[run,None]+cost<=32)
            valid=available.any(1)
            stopped[run[~valid]]=True
            run=run[valid]
            available=available[valid]
            if not len(run):
                break
            if adaptive:
                # Inspect the most plausible surviving state and its most plausible opposite practical class.
                scores=np.where(active[run],ll[run],-np.inf)
                best=scores.argmax(1)
                alternative=np.where(label[None,:]!=label[best,None],scores,-np.inf).argmax(1)
                value=((mu[best]-mu[alternative])**2)/(2*.25**2*cost)
                choice=np.where(available,value,-np.inf).argmax(1)
            else:
                choice=action_order[available[:,action_order].argmax(1)]
            y=mu[true[run],choice]+tape[run,choice]+shift
            ll[run]-=.5*((y[:,None]-mu[:,choice].T)/.25)**2
            used[run,choice]=True
            paid[run]+=cost[choice]
            evidence=logsumexp(ll[run],axis=1,keepdims=True)-np.log(len(mu))-ll[run]
            active[run]&=evidence<np.log(20)
            pos=(active[run]&(label!=1)).sum(1)==0
            neg=(active[run]&(label!=-1)).sum(1)==0
            nonempty=active[run].any(1)
            decided[run]=np.where(nonempty,pos.astype(int)-neg.astype(int),0)
            stopped[run]=(pos|neg)|~nonempty
        correct=(decided!=0)&(decided==label[true])
        wrong=(decided!=0)&(decided!=label[true])
        n_wrong=wrong.sum()
        upper=beta.ppf(.95,n_wrong+1,R-n_wrong) if n_wrong<R else 1.
        rows.append([shift,adaptive,R,correct.mean(),wrong.mean(),(decided==0).mean(),
                     active[np.arange(R),true].mean(),paid.mean(),paid.max(),upper])
pd.DataFrame(rows,columns="shift adaptive n correct wrong abstain catalogue_coverage mean_cost max_cost wrong_upper95".split()).to_csv("RSRI_RESULTS.csv",index=False)

# Prospective ordering of split roles. This evaluates truncation of the loss direction, not whole-field reconstruction.
O=z["O"].astype(float)
train=dates.year==2023
sel=(dates.year==2024)&(dates.month<=6)
cal=(dates.year==2024)&(dates.month>6)
test=dates.year==2025
center=O[train].mean(0)
_,_,vh=np.linalg.svd(O[train]-center,full_matrices=False)
qall=-2*(z["E"]-z["T"])*w
rows=[]
for k in (2,5,10,20):
    residual=O-center-(O-center)@vh[:k].T@vh[:k]
    drift=abs((qall*residual).sum(1))
    full=abs(residual).max(1)
    # Ordinal finite-sample quantile. Archived days are dependent.
    def upper(v):
        return np.sort(v[cal])[int(np.ceil((cal.sum()+1)*.95))-1]
    rows.append([k,drift[sel].mean(),upper(drift),upper(full),
                 (drift[test]<=upper(drift)).mean(),(full[test]<=upper(full)).mean(),
                 np.quantile(drift[test],.95)])
pd.DataFrame(rows,columns="rank selection_mae contrast_radius field_radius contrast_coverage field_coverage test_q95".split()).to_csv("EOF_RESULTS.csv",index=False)
