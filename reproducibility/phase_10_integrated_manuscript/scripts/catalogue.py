"""Reuse the exact Phase 9C catalogue construction. Compare on new matched tapes."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import beta
import os
source=Path('../phase_09_optimal_observation/phase_09c/scripts/run.py').read_text()
# Only the deterministic array construction, before its random stream.
exec(source[source.index('M=Path('):source.index('rng=np.random')])
R=5000
rng=np.random.default_rng(101095)
true=rng.integers(len(mu),size=R)
noise=rng.normal(0,.25,(R,len(q)))
anchor=rng.normal(0,.08,noise.shape)
fee=np.where(np.arange(len(q))%5==0,2,1)
out=[]
for method in ('legacy','paired_fixed','paired_adaptive','paired_sign'):
    paired=method!='legacy'
    model=states if paired else mu
    cost=fee+int(paired)
    for shift in (0,1.5):
        ll=np.zeros((R,len(mu)))
        active=np.ones_like(ll,bool)
        available=np.ones_like(noise,bool)
        paid=np.zeros(R,int)
        decided=np.zeros(R,int)
        stop=np.zeros(R,bool)
        logbet=np.zeros_like(ll)
        for t in range(32):
            run=np.flatnonzero(~stop)
            if not len(run):break
            can=available[run]&(paid[run,None]+cost<=32)
            run,can=run[can.any(1)],can[can.any(1)]
            if not len(run):break
            scores=np.where(active[run],ll[run],-np.inf)
            best=scores.argmax(1)
            other=np.where(label[None,:]!=label[best,None],scores,-np.inf).argmax(1)
            priority=abs(q)/cost if method=='paired_fixed' else (model[best]-model[other])**2/cost
            j=np.where(can,priority,-np.inf).argmax(1)
            available[run,j]=False
            paid[run]+=cost[j]
            bias=offset[true[run]]+shift
            y=states[true[run],j]+bias+noise[run,j]
            if paired:y-=bias+anchor[run,j]
            residual=y[:,None]-model[:,j].T
            if method=='paired_sign':
                toward=np.sign(model[best,j,None]-model[:,j].T)
                logbet[run]+=np.log1p(.8*toward*np.sign(residual))
                evidence=logbet[run]
            ll[run]-=.5*residual**2/(.25**2+paired*.08**2)
            if method!='paired_sign':
                evidence=logsumexp(ll[run],axis=1,keepdims=True)-np.log(len(mu))-ll[run]
            active[run]&=evidence<np.log(20)
            plus=~(active[run]&(label!=1)).any(1)
            minus=~(active[run]&(label!=-1)).any(1)
            decided[run]=plus.astype(int)-minus.astype(int)
            stop[run]=plus|minus
        correct=(decided!=0)&(decided==label[true])
        wrong=(decided!=0)&~correct
        k=wrong.sum()
        out.append([method,shift,R,correct.mean(),wrong.mean(),(decided==0).mean(),active[np.arange(R),true].mean(),paid.mean(),paid.max(),
                    beta.ppf(.025,k,R-k+1) if k else 0,beta.ppf(.975,k+1,R-k)])
pd.DataFrame(out,columns='method shift n correct wrong abstain retained cost worst error_lo error_hi'.split()).to_csv('results/catalogue.csv',index=False)
