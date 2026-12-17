"""Equal-cost policy stress tests on finite shelf-switching states with known score."""
import argparse
import json
from pathlib import Path
from itertools import product

import numpy as np
import pandas as pd
from scipy.stats import norm

PHASE=Path(__file__).resolve().parents[1]
CFG=json.loads((PHASE/"PROTOCOL.json").read_text())["uncertainty_validation"]
ACTIONS=("regime","left","right","direct")
COST=np.array([1,2,3,7])
BUDGETS=np.array([4,8,12,16,24,36])
DELTA=.20
SIGMA=.35
ALPHA=CFG["alpha"]
DESIGNS=("random","uniform","proxy_disagreement","loss_leverage","adaptive_directional",
         "robust_directional","physical_directional")
EFFECTS=(-1.5,-.55,0,.55,1.5)


def states(bias_levels, coupled):
    raw=[(r,u,v,d,b) for r,u,v,b in product((-1,1),EFFECTS,EFFECTS,bias_levels)
         for d in ((u if r<0 else v,) if coupled else EFFECTS)]
    st=np.asarray(raw)
    means=st[:,:4].copy()
    means[:,1:3]+=st[:,4,None]
    return st[:,3],means


def campaign(policy, tape, present, priorities, candidate):
    score,model=candidate
    live=np.ones(len(score),dtype=bool)
    total=np.zeros(len(COST))
    count=np.zeros(len(COST),int)
    attempts=np.zeros(len(COST),int)
    affordable_limit=BUDGETS[-1]
    spending=0
    labels=[]
    history=[(0,-1.5,1.5,0,True)]
    while spending<affordable_limit:
        allowed=np.flatnonzero(COST+spending<=affordable_limit)
        if not len(allowed):
            break
        if policy=="random":
            value=priorities[len(labels),allowed]
        elif policy=="uniform":
            value=-attempts[allowed]-.001*allowed
        elif policy in {"proxy_disagreement","loss_leverage"}:
            fixed={"proxy_disagreement":np.array([.20,1.15,1.40,.62]),
                   "loss_leverage":np.array([0.,.22,.16,1.])}[policy]
            value=fixed[allowed]/(1+.21*attempts[allowed])
        else:
            m=model[live]
            d=score[live]
            if np.ptp(d) == 0:
                break
            plus=d>d.min()+.75*np.ptp(d)
            minus=d<d.min()+.25*np.ptp(d)
            raw=np.abs(m[plus].mean(axis=0)-m[minus].mean(axis=0))/np.sqrt(1+count)
            if policy=="physical_directional":
                raw+=.9*m.std(axis=0)/np.sqrt(1+count)
            value=(raw/np.sqrt(COST))[allowed]
        a=allowed[np.argmax(value)]
        j=attempts[a]
        attempts[a]+=1
        spending+=COST[a]
        labels.append(a)
        lo,hi=history[-1][1:3]
        direction=0
        if present[a,j]:
            count[a]+=1
            total[a]+=tape[a,j]
            k=count[a]
            rad=SIGMA*np.sqrt(2*np.log(2*np.pi**2*len(COST)*k*k/(6*ALPHA))/k)
            live &= np.abs(model[:,a]-total[a]/k) <= rad+1e-10
            if not live.any():
                history.append((spending,np.nan,np.nan,0,False))
                break
            lo,hi=score[live].min(),score[live].max()
            direction=1 if lo>DELTA else -1 if hi < -DELTA else 0
        history.append((spending,lo,hi,direction,True))
        if direction:
            break
    result=[]
    for b in BUDGETS:
        snapshot=next(row for row in reversed(history) if row[0]<=b)
        result.append(snapshot)
    return np.asarray(result,float)


def run(common_state=False):
    N=CFG["n_trials_per_law"]
    lenses={"random":states([0.],True),"uniform":states([0.],True),
            "proxy_disagreement":states([0.],True),"loss_leverage":states([0.],True),
            "adaptive_directional":states([0.],True),
            "robust_directional":states([-.4,0.,.4],False),
            "physical_directional":states([-.4,0.,.4],True)}
    if common_state:
        common=states([-.4,0.,.4],True)
        lenses={key:common for key in DESIGNS}
    rows=[]
    trials=[]
    for law in CFG["controls"]:
        # The seed vector creates one common replicate stream, reused by all policies.
        master=np.random.default_rng(np.random.SeedSequence(CFG["seeds"]))
        mode=master.choice([-1.,1.],N,p=[.2,.8] if law=="shift" else [.5,.5])
        left=master.choice(EFFECTS,N)
        right=master.choice(EFFECTS,N)
        effect=np.where(mode<0,left,right)
        b=master.choice([-.4,0.,.4],N)
        if law=="shared_bias_outside":
            b=master.choice([-1.2,1.2], N)
        size=(N,len(COST),BUDGETS[-1])
        z=master.normal(size=size)*SIGMA
        if law=="heavy_tail":
            z=master.standard_t(3,size=size)*SIGMA/np.sqrt(3)
        mean=np.column_stack([mode,left+b,right+b,effect])
        valid=np.ones(size,bool)
        if law=="mnar":
            # The selected mean of the residual is nonzero in this deliberately invalid class.
            valid[:,1:3]=z[:,1:3]>-.10*np.sign(mean[:,1:3,None])
        tape=z+mean[:,:,None]
        pri=master.random(size=(N,BUDGETS[-1],len(COST)))
        for policy in DESIGNS:
            estimates=np.stack([campaign(policy,tape[i],valid[i],pri[i],lenses[policy]) for i in range(N)])
            true_sign=np.sign(effect)
            for j,cost in enumerate(BUDGETS):
                acq,lo,hi,dist,feas=estimates[:,j].T
                for label in ["all","tie","small","large"]:
                    sel=(np.ones(N,bool) if label=="all" else effect==0 if label=="tie" else
                         abs(effect)==.55 if label=="small" else abs(effect)==1.5)
                    declared=dist[sel]!=0
                    wrong=declared&(dist[sel]!=true_sign[sel])
                    correct=declared&(dist[sel]==true_sign[sel])
                    spans=hi[sel]-lo[sel]
                    contains=feas[sel].astype(bool)&(lo[sel]<=effect[sel])&(hi[sel]>=effect[sel])
                    def wilson(rate):
                        zz=norm.ppf(.975)
                        n=sel.sum()
                        ctr=(rate+zz**2/(2*n))/(1+zz**2/n)
                        hw=zz*np.sqrt((rate*(1-rate)+zz**2/(4*n))/n)/(1+zz**2/n)
                        return max(0,ctr-hw),min(1,ctr+hw)
                    w0,w1=wilson(wrong.mean())
                    p0,p1=wilson(correct.mean())
                    rows.append(dict(law=law,policy=policy,budget=int(cost),effect_stratum=label,
                        n=int(sel.sum()),ever_wrong=wrong.mean(),wrong_lo=w0,wrong_hi=w1,
                        correct=correct.mean(),correct_lo=p0,correct_hi=p1,abstain=(~declared).mean(),
                        feasible_coverage=contains.mean(),infeasible=(~feas[sel].astype(bool)).mean(),
                        mean_feasible_width=np.nanmean(spans),mean_cost=acq[sel].mean(),
                        mean_first_cost=np.mean(acq[sel][declared]) if declared.any() else np.nan))
            trials.append(dict(law=law,policy=policy,trials=N,seed_vector="/".join(map(str,CFG["seeds"])),
                               max_budget=int(BUDGETS[-1]),nominal_noise_sigma=SIGMA,costs="1/2/3/7",
                               simulated_overlap=True))
        print("checked",law,N,"matched per policy",flush=True)
    stem="stochastic_common_state" if common_state else "stochastic"
    pd.DataFrame(rows).to_csv(PHASE/f"results/{stem}_operating.csv",index=False)
    pd.DataFrame(trials).to_csv(PHASE/f"results/{stem}_tapes.csv",index=False)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--common-state",action="store_true")
    run(cli.parse_args().common_state)
