"""Paired action certificate with sign bets. Synthetic finite catalogue."""
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import beta

N=5000
rng=np.random.default_rng(100718)
x=np.linspace(-1,1,40)
d=np.array([-.4,-.16,0,.16,.4])
field=16+d[:,None]*(1+.7*np.sin(4*x))+np.cos(4*x)
# q is the average, so the reference contrasts equal d
assert np.allclose((field-field[2]).mean(1),d)
fee=1+(np.arange(len(x))%4==0)
out=[]
for scenario in ['0','0.5','1','1.5','2','drift','heavy','mnar','scale','coherent','fault','alias']:
    true=rng.integers(5,size=N)
    truth=np.sign(d[true])
    noise=rng.normal(size=(N,len(x)))
    cal=rng.normal(size=noise.shape)*.08
    if scenario=='heavy': noise=rng.standard_t(2,noise.shape)
    if scenario=='scale': noise*=2
    noise*=.16
    if scenario=='fault': noise[:,::3]+=1.
    if scenario=='coherent': noise+=rng.normal(size=(N,1))*.25
    base=field[true]
    if scenario=='alias': base=field[4-true]
    shift=float(scenario) if scenario[0].isdigit() else 0
    hidden=base+noise
    missing=rng.random(noise.shape)<(.05 if scenario!='mnar' else np.where(noise>0,.8,.05))
    for method in ['legacy','paired_fixed','paired_adaptive']:
        paired=method!='legacy'
        cost=fee+int(paired)
        ll=np.zeros((N,len(d)))
        active=np.ones_like(ll,bool)
        available=np.ones_like(noise,bool)
        decision=np.zeros(N)
        spent=np.zeros(N)
        stop=np.zeros(N,bool)
        for t in range(40):
            idx=np.flatnonzero(~stop)
            if not len(idx): break
            can=available[idx]&(spent[idx,None]+cost<=64)
            stop[idx[~can.any(1)]]=True
            idx=idx[can.any(1)]
            if not len(idx): break
            if method=='paired_fixed':
                priority=(field[-1]-field[0])**2/cost
            else:
                score=np.where(active[idx],ll[idx],-np.inf)
                best=score.argmax(1)
                rival=np.where(np.sign(d)[None,:]!=np.sign(d[best,None]),score,-np.inf).argmax(1)
                priority=(field[best]-field[rival])**2/cost
            j=np.where(available[idx]&(spent[idx,None]+cost<=64),priority,-np.inf).argmax(1)
            spent[idx]+=cost[j]
            available[idx,j]=False
            ok=~missing[idx,j]
            i=idx[ok]; j=j[ok]
            bias=shift+(.1*t if scenario=='drift' else 0)
            observed=hidden[i,j]+bias
            if paired: observed-=bias+cal[i,j]
            residual=observed[:,None]-field[:,j].T
            if paired:
                # Two persistent sign bets per candidate. Median symmetry required.
                if t==0: sums=np.zeros_like(ll); counts=np.zeros(N)
                sums[i]+=np.sign(residual)
                counts[i]+=1
                loge=.5*counts[i,None]*np.log(.36)+np.logaddexp(sums[i]*np.log(3),-sums[i]*np.log(3))-np.log(2)
                ll[i]-=abs(residual)
            else:
                ll[i]-=.5*(residual/.16)**2
                loge=logsumexp(ll[i],axis=1,keepdims=True)-np.log(5)-ll[i]
            active[i]&=loge<np.log(20)
            pos=~(active[i]&(d<=.1)).any(1)
            neg=~(active[i]&(d>=-.1)).any(1)
            decision[i]=pos.astype(int)-neg.astype(int)
            stop[i]=pos|neg
        wrong=(decision!=0)&(decision!=truth)
        right=(decision!=0)&~wrong
        k=wrong.sum()
        out.append([scenario,method,N,right.mean(),wrong.mean(),(decision==0).mean(),
                    active[np.arange(N),true].mean(),spent.mean(),spent.max(),
                    beta.ppf(.025,k,N-k+1) if k else 0,beta.ppf(.975,k+1,N-k) if k<N else 1])
pd.DataFrame(out,columns='scenario method n correct wrong abstain retained cost worst error_lo error_hi'.split()).to_csv('results/risk.csv',index=False)
