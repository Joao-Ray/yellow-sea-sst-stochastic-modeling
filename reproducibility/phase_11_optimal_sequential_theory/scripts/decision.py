"""Constrained finite-history realization-plan LP with a shared latent bit.
Flow is conditional on an observation sequence. Nature probabilities enter only payoffs.
"""
from itertools import product
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import pandas as pd

hyp=np.arange(3)
states=np.array(list(product([-1,0,1],[-1,1])))
type_id=np.repeat(hyp,2)
price=np.array([1.,.65,1.55])
# Persistent fair random sign, shared by ordinary and calibration channels.
import sys
strong="--strong" in sys.argv
p=.5+(.40 if strong else .23)*states[:,0]+(.08 if strong else .22)*states[:,1]
if "--separated" in sys.argv:
    p=.5+.46*states[:,0]+.03*states[:,1]
r=.5+.37*states[:,1]
P=[np.c_[1-p,p],np.c_[1-r,r]]
P.append(np.stack([P[0][:,a]*P[1][:,b] for a,b in product(range(2),repeat=2)],axis=1))

def solve(policy,H,alpha,power):
    cols=[]; eq=[]; rhs=[]; terminal=[]
    records=[]
    def visit(depth,nature,parent,spent,path=""):
        row=len(rhs)
        rhs.append(float(parent is None))
        if parent is not None: eq.append((row,parent,-1.))
        prob=nature.reshape(3,2).sum(1)
        conditional=nature/prob[type_id]
        def add(obj,wrong,good):
            i=len(cols)
            cols.append([obj,*wrong,*(-good)])
            eq.append((row,i,1.))
            return i
        for answer in (-1,0,1):
            w=prob*((answer!=0)&(hyp!=answer+1))
            g=prob*((answer!=0)&(hyp==answer+1))
            i=add(0,w,g)
            records.append((path,parent,i,str(answer)))
            terminal.append((i,spent,prob,w,g,answer))
        if depth>=H:return
        options=range(3)
        if policy=='precommit': options=[plan[depth]]
        elif policy!='optimal':
            predictive=[(conditional[:,None]*m).reshape(3,2,-1).sum(1) for m in P]
            best,rival=prob.argsort(kind='stable')[::-1][:2]
            if policy=='pair-KL':
                value=[sum(v[best]*np.log(v[best]/v[rival]))/c for v,c in zip(predictive,price)]
            elif policy=='information':
                post=prob/prob.sum()
                value=[sum(post@ (v*np.log(v/(post@v))))/c for v,c in zip(predictive,price)]
            elif policy=='joint':
                value=[0,0,1]
            elif policy=='adaptive':
                # A one-step maximin KL for the leading class against its two alternatives.
                value=[min(sum(v[best]*np.log(v[best]/v[alt])) for alt in range(3) if alt!=best)/c for v,c in zip(predictive,price)]
            options=[int(np.argmax(value))]
        for j in options:
            i=add(price[j]*prob.mean(),np.zeros(3),np.zeros(3))
            records.append((path,parent,i,'OCJ'[j]))
            for y,prob_out in enumerate(P[j].T):
                visit(depth+1,nature*prob_out,i,spent+price[j],path+"OCJ"[j]+str(y))
    if policy=='precommit':
        rhs.append(1.)
        for plan in product(range(3),repeat=H):
            i=len(cols)
            cols.append([0.]*7)
            eq.append((0,i,1.))
            visit(0,np.full(6,.5),i,0.)
    else: visit(0,np.full(6,.5),None,0.)
    ii,jj,v=zip(*eq)
    A=coo_matrix((v,(ii,jj)),shape=(len(rhs),len(cols))).tocsr()
    obj,*constraints=np.array(cols).T
    bound=np.array([alpha]*3+[-power,0,-power])
    res=linprog(obj,A_ub=constraints,b_ub=bound,A_eq=A,b_eq=rhs,method='highs',
                options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not res.success:
        print(H,policy,res.message);return []
    if strong and policy in ('optimal','precommit'):
        np.savetxt('results/'+policy+'.multipliers.txt',-res.ineqlin.marginals)
    dual=bound@res.ineqlin.marginals+np.array(rhs)@res.eqlin.marginals
    slack=obj-A.T@res.eqlin.marginals-np.array(constraints).T@res.ineqlin.marginals
    err=max(abs(dual-res.fun),abs(res.eqlin.residual).max(),-slack.min(),-res.ineqlin.residual.min())
    if policy=="optimal" and H==4 and strong:
        pd.DataFrame([(path or "root",action,res.x[i]/(1 if parent is None else res.x[parent])) for path,parent,i,action in records if res.x[i]>1e-10],columns=["path","action","prob"]).to_csv("results/policy.csv",index=False)
    rows=[]
    for k in hyp:
        mass=np.array([res.x[i]*p[k] for i,s,p,w,g,a in terminal])
        costs=np.array([s for i,s,p,w,g,a in terminal])
        wrong=sum(res.x[i]*w[k] for i,s,p,w,g,a in terminal)
        good=sum(res.x[i]*g[k] for i,s,p,w,g,a in terminal)
        order=costs.argsort()
        assert abs(mass.sum()-1)<1e-7 and err<1e-7
        rows.append([policy,H,k-1,alpha,power,good,wrong,1-good-wrong,mass@costs,
                     costs[order][np.searchsorted(mass[order].cumsum(),.95)],costs[mass>1e-10].max(),res.fun,dual,err,len(cols)])
    return rows
if __name__=='__main__':
    out=[]
    for h in (3,4):
        for policy in ('optimal','precommit','pair-KL','information','adaptive','joint'):
            out.extend(solve(policy,h,.05,.30))
    df=pd.DataFrame(out,columns='policy horizon class_id alpha power correct wrong abstain mean p95 max avg_cost dual max_residual variables'.split())
    df.to_csv('results/'+('separated' if '--separated' in sys.argv else 'optimal' if strong else 'weak')+'.csv',index=False)
    print(df.round(5).to_string(index=False))
