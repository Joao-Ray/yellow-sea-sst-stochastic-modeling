"""Post hoc stopping sensitivity. Calibrate the maximum across all scheduled looks."""
from sparse import load,dates
import numpy as np
import pandas as pd
rows=[]
for area,k in [('Yellow',20),('Shelf',5),('NorthSeaWide',5)]:
    O,x,y,a,b,w=load(area)
    train=dates.year==2023
    center=O[train].mean(0)
    _,s,V=np.linalg.svd(O[train]-center,full_matrices=False)
    U=V[:k].T
    prior=s[:k]**2/(train.sum()-1)
    rng=np.random.default_rng(100718)
    n=len(w)
    fit=dates.year>=2024
    q=(-2*w*(a-b))[fit]
    c=((a-b)*(a+b)*w).sum(1)[fit]
    noise=rng.normal(0,.16,(len(q),n))
    anchor=rng.normal(0,.08,len(q))
    disclosed=O[fit]+noise-anchor[:,None]
    looks=[6,12,18,24]
    pred=[];scale=[]
    for t,h in enumerate(q):
        P=np.diag(prior)
        selected=[]
        values=[];se=[]
        for j in range(24):
            gain=(U@(P@(U.T@h)))**2/((U@P*U).sum(1)+.16**2)
            gain[selected]=-1
            i=gain.argmax()
            selected.append(i)
            m=P@U[i]
            P-=np.outer(m,m)/(.16**2+U[i]@m)
            if j+1 in looks:
                H=U[selected]
                W=np.linalg.inv(.16**2*np.eye(j+1)+.08**2)
                cov=np.linalg.inv(np.diag(1/prior)+H.T@W@H)
                z=cov@H.T@W@(disclosed[t,selected]-center[selected])
                values.append(c[t]+h@(center+U@z))
                se.append(np.sqrt(h@U@cov@U.T@h+.01**2))
        pred.append(values);scale.append(se)
    pred=np.array(pred);scale=np.array(scale)
    truth=c+(q*O[fit]).sum(1)
    cal=dates[fit].year==2024
    err=abs(pred-truth[:,None])
    score=(err[cal]/scale[cal]).max(1)
    r=np.sort(score)[int(np.ceil(.95*(len(score)+1)))-1]
    covered=(err<=r*scale).all(1)
    sign=(pred-r*scale>.1).astype(int)-(pred+r*scale<-.1).astype(int)
    for policy in ['last','first']:
        pos=np.where((sign!=0).any(1),(sign!=0).argmax(1),3) if policy=='first' else np.full(len(sign),3)
        call=sign[np.arange(len(sign)),pos]
        correct=call*truth>.10
        wrong=(call!=0)&~correct
        for i in np.flatnonzero(~cal):
            rows.append([area,policy,dates[fit][i].date(),looks[pos[i]]+1,covered[i],correct[i],wrong[i],call[i]==0])
t=pd.DataFrame(rows,columns='area policy date price joint_coverage correct wrong abstain'.split())
t.groupby(['area','policy']).mean(numeric_only=True).to_csv('results/stopping.csv')
print(t.groupby(['area','policy']).mean(numeric_only=True).to_string())
