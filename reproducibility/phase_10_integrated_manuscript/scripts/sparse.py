"""Fit from disclosed sites only. Score full held-out fields after prediction."""
from pathlib import Path
import numpy as np
import pandas as pd
import netCDF4 as nc
from scipy.spatial.distance import cdist

root=Path('../../..')
z=np.load(root/'fields.npz')
dates=pd.DatetimeIndex(z['dates'])
def load(area):
    if area=='NorthSeaWide':
        parts=[]
        for year in range(2023,2026):
            with nc.Dataset(root/f'cert6/NorthSeaWide{year}.nc') as f:
                xx,yy=np.meshgrid(f['lon'][:].data,f['lat'][:].data)
                valid=(xx<3)&(yy<57)&(xx>=1)&(yy>=55)
                parts.append(f['sst'][:].filled(np.nan)[:,valid])
        O=np.concatenate(parts).astype(float)
        x,y=xx[valid],yy[valid]
    else:
        keep=np.ones(len(z['lat']),bool)
        if area=='Shelf':
            keep=(z['lat']>=35)&(z['lat']<37)&(z['lon']>=122)&(z['lon']<124)
        x,y=z['lon'][keep],z['lat'][keep]
        O=z['O'][:,keep].astype(float)
    assert np.isfinite(O).all()
    a=np.roll(O,30,axis=0)
    b=2*a-np.roll(O,37,axis=0)
    if area=='Yellow': a,b=z['E'],z['T']
    w=np.cos(np.deg2rad(y)).astype(float)
    return O,x,y,a,b,w/w.sum()

def study(area):
    O,x,y,a,b,w=load(area)
    train=dates.year==2023
    fit=dates.year>=2024
    test=dates[fit].year==2025
    center=O[train].mean(0)
    _,s,V=np.linalg.svd(O[train]-center,full_matrices=False)
    q=-2*w*(a-b)
    c=((a-b)*(a+b)*w).sum(1)
    q=q[fit]
    rng=np.random.default_rng(100718)
    n=len(w)
    dist=cdist(np.c_[90*x,111*y],np.c_[90*x,111*y])
    # Independent sensor component and a noisy simultaneous offset reference.
    bias=.7+np.sin(np.arange(len(q))*.2)
    noise=rng.normal(0,.16,(len(q),n))
    anchor=bias+rng.normal(0,.08,len(q))
    obs=O[fit]+noise+bias[:,None]
    covariance=np.exp(-dist/60)
    spatial=np.flatnonzero(np.ones(n,bool))
    fixed=rng.choice(spatial,24,replace=False)
    results=[]
    for k in ([5,10,20] if area=='Yellow' else [5]):
        U=V[:k].T
        scale=s[:k]**2/(train.sum()-1)
        for method in ('LS','GLS','ridge','Bayes','Huber','GP','c-greedy','paired-greedy'):
            estimates=[];condition=[]
            for t,direction in enumerate(q):
                sites=fixed
                if method in ('c-greedy','paired-greedy'):
                    P=np.diag(scale)
                    sites=[]
                    h=direction@U
                    for _ in range(24):
                        gains=(U@(P@h))**2/((U@P*U).sum(1)+.16**2)
                        gains[sites]=-1
                        site=gains.argmax()
                        sites.append(site)
                        v=P@U[site]
                        P-=np.outer(v,v)/(.16**2+U[site]@v)
                    sites=np.array(sites)
                H=U[sites]
                r=obs[t,sites]-center[sites]-anchor[t]
                W=np.eye(24)/.16**2
                if method in ('GLS','Bayes','paired-greedy'):
                    W=np.linalg.inv(.16**2*np.eye(24)+.08**2*np.ones((24,24)))
                if method=='GP':
                    K=covariance[:,sites]
                    pred=K@np.linalg.solve(K[sites]+.16**2*np.eye(24)+.08**2,r)
                else:
                    penalty=np.zeros(k)
                    if method=='ridge': penalty[:]=1.
                    if method in ('Bayes','c-greedy','paired-greedy'): penalty=1/scale
                    for _ in range(5 if method=='Huber' else 1):
                        coef=np.linalg.solve(H.T@W@H+np.diag(penalty),H.T@W@r)
                        if method=='Huber':
                            W=np.diag(np.minimum(1,.3/np.maximum(abs(r-H@coef),1.e-9)))/.16**2
                    pred=U@coef
                estimates.append(pred+center)
                condition.append(np.linalg.cond(H))
                if t==400 and k==5 and method=='paired-greedy':
                    np.savez_compressed(f'source_data/{area}.npz',x=x,y=y,U=U,q=direction,pred=pred+center,sites=sites,field=O[fit][t],gap=(a-b)[fit][t])
            estimates=np.asarray(estimates)
            predD=c[fit]+(q*estimates).sum(1)
            ref=c[fit]+(q*O[fit]).sum(1)
            error=abs(predD-ref)
            field=abs(estimates-O[fit]).max(1)
            def bound(v):
                return np.sort(v[~test])[int(np.ceil(.95*((~test).sum()+1)))-1]
            radius=bound(error)
            sign=np.where(predD-radius>.10,1,np.where(predD+radius<-.10,-1,0))
            correct=(sign*ref>.10)&(sign!=0)
            wrong=(sign!=0)&~correct
            results.append([area,k,method,n,test.sum(),np.mean(condition),radius,np.mean(error[test]),
                            (error[test]<=radius).mean(),(field[test]<=bound(field)).mean(),correct[test].mean(),wrong[test].mean(),(sign[test]==0).mean()])
    return results
if __name__=='__main__':
    rows=[]
    for area in ('Shelf','NorthSeaWide','Yellow'):
        rows.extend(study(area))
        pd.DataFrame(rows,columns='area rank method cells days condition radius mae coverage full_coverage correct wrong abstain'.split()).to_csv('results/sparse.csv',index=False)
