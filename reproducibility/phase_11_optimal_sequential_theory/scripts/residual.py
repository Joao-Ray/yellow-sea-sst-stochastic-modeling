"""Matched 40-site tapes and inference on contrasts invariant to a common residual."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import beta
import hashlib
p=Path('../phase_10_integrated_manuscript/scripts/risk.py')
assert hashlib.sha256(p.read_bytes()).hexdigest() in (p.parents[1]/'SHA256SUMS').read_text()
# Recreate all draws before the coherent scenario using the original audited generator.
prefix=p.read_text().split("    for method in")[0]
exec(prefix.replace(",'fault','alias'",""))
assert scenario=='coherent'
sigma2=.16**2+.08**2
R=np.arange(N)
results=[]
for rule in ['original','naive-gaussian','known','low-tau','eliminate','eliminate-fixed','paired-sign']:
    ll=np.zeros((N,len(d)))
    active=np.ones_like(ll,bool)
    available=np.ones_like(noise,bool)
    paid=np.zeros(N)
    decision=np.zeros(N)
    stopped=np.zeros(N,bool)
    count=np.zeros(N)
    total=np.zeros_like(ll)
    wealth=np.zeros_like(ll)
    for step in range(40):
        idx=np.where(~stopped)[0]
        cost=fee+1
        can=available[idx]&(paid[idx,None]+cost<=64)
        ok=can.any(1)
        stopped[idx[~ok]]=True
        idx=idx[ok]
        if not len(idx): break
        scores=np.where(active[idx],ll[idx],-np.inf)
        best=scores.argmax(1)
        rival=np.where(np.sign(d)[None,:]!=np.sign(d[best,None]),scores,-np.inf).argmax(1)
        delta=field[best]-field[rival]
        if rule=='original':
            priority=delta**2/cost
        else:
            prior={'known':sigma2/.25**2,'low-tau':sigma2/.05**2,'naive-gaussian':np.inf}.get(rule,0.)
            denom=count[idx]+prior
            # total(rival)-total(best) is the accumulated difference of predicted means
            running=total[idx,rival]-total[idx,best]
            gain=delta-running[:,None]/np.maximum(denom[:,None],1)
            priority=gain**2/cost
            if rule=='eliminate-fixed':
                order=np.argsort((field[4]-field[0]))
                priority=np.zeros_like(gain)
                priority[:,np.ravel(np.column_stack([order[:20],order[::-1][:20]]))]=np.arange(40,0,-1)
        j=np.where(can[ok],priority,-np.inf).argmax(1)
        available[idx,j]=False
        paid[idx]+=cost[j]
        valid=~missing[idx,j]
        i=idx[valid];j=j[valid]
        residual=hidden[i,j,None]-cal[i,j,None]-field[:,j].T
        if rule=='original':
            total[i]+=np.sign(residual)
            e=.5*(count[i,None]+1)*np.log(.36)+np.logaddexp(total[i]*np.log(3),-total[i]*np.log(3))-np.log(2)
            ll[i]-=abs(residual)
        else:
            m=(count[i]+prior)[:,None]
            innovation=residual-total[i]/np.maximum(m,1)
            var=sigma2*(1+1/np.maximum(m,1))
            if rule=='paired-sign':
                direction=np.sign(innovation-innovation[np.arange(len(i)),best[valid],None])
                wealth[i]+=np.where(m>0,np.log1p(.8*direction*np.sign(innovation)),0)
                e=wealth[i]
            ll[i]-=np.where(m>0,.5*innovation**2/var,0)
            total[i]+=residual
            if rule!='paired-sign':
                e=logsumexp(ll[i],axis=1,keepdims=True)-np.log(5)-ll[i]
        count[i]+=1
        active[i]&=e<np.log(20)
        pos=~(active[i]&(d<=.1)).any(1)
        neg=~(active[i]&(d>=-.1)).any(1)
        decision[i]=pos.astype(int)-neg.astype(int)
        stopped[i]=pos|neg
    wrong=(decision!=0)&(decision!=truth)
    right=(decision!=0)&(decision==truth)
    k=wrong.sum()
    results.append([rule,N,k,wrong.mean(),right.mean(),(decision==0).mean(),active[R,true].mean(),paid.mean(),*np.quantile(paid,[.9,.99,1]),beta.ppf(.025,k,N-k+1) if k else 0,beta.ppf(.975,k+1,N-k)])
    if rule=='original':
        assert k==756 and right.sum()==2702
    np.savez_compressed('results/'+rule+'.npz',true=true,decision=decision,paid=paid)
r=pd.DataFrame(results,columns='rule n errors wrong correct abstain coverage mean p90 p99 max lo hi'.split())
r.to_csv('results/residual.csv',index=False)
print(r.to_string(index=False))
