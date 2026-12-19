"""Post hoc tests on the spring Bohai result. Use no other seasons for model selection."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from pathlib import Path
root=Path('../phase_26_sst_validation')
q=pd.read_csv(root/'analysis/geography.csv')
ids=q.region.values==0
T=np.load(root/'source/daily.npz')['T'][:,ids].astype(float)
dates=pd.date_range('1982-01-01','2025-12-31')
t=np.arange(len(T))/365.2425
a=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(t)),np.sin(a),np.cos(a),t-t.mean()]
spring=dates.month.isin([3,4,5])
def cor(x,y):
    x=x-x.mean(0)
    y=y-y.mean(0)
    return (x*y).sum(0)/np.sqrt((x*x).sum(0)*(y*y).sum(0))
def rank(a):
    return (rankdata(a,axis=1)-.5)/a.shape[1]-.5
def calc(strict):
    rows=[]
    for year in range(1996,2026):
        test=np.where(spring&(dates.year==year))[0]
        n=test[0]-30
        Z=T-X@np.linalg.lstsq(X[:n],T[:n],rcond=None)[0]
        train=np.where(spring&(np.arange(len(T))<n))[0]
        maximum=90
        m=np.full(T.shape[1],maximum+1)
        for k in range(1,maximum+1):
            v=train[train>=k]
            if strict:v=v[spring[v-k]]
            if k==7:
                L=cor(Z[v-7],Z[v])
                if strict:test=test[spring[test-7]]
                A=cor(Z[test-7],Z[test])
            m[(m>k)&(cor(Z[v-k],Z[v])<=1/np.e)]=k
            if k>=7 and (m<=k).all():break
        rows.append([m,A,L])
    return np.array(rows).transpose(1,0,2)
out=[]
fields=[calc(False),calc(True)]
np.savez_compressed('spring_fields.npz',fields=fields,cell=np.flatnonzero(ids))
for mode in ['target','inside']:
  for validation in ['target','inside']:
   for cap in [60,90]:
    raw=np.stack([np.minimum(fields[mode=='inside'][0],cap+1),*fields[validation=='inside'][1:]])
    M,Y,L=map(rank,raw)
    H=np.zeros_like(Y)
    for i in range(2,len(Y)):H[i]=Y[:i-1].mean(0)
    for window in ['fixed','2006-14','expanding','rolling10','rolling5']:
        for key in ['H','HL']:
            a=[];b=[];coef=[]
            for i in range(20,30):
                l,h={'fixed':(5,19),'2006-14':(10,19),'expanding':(5,i-1),
                     'rolling10':(i-11,i-1),'rolling5':(i-6,i-1)}[window]
                for flag,store in [(False,a),(True,b)]:
                    d=np.stack([H]+([L] if key=='HL' else [])+([M] if flag else []),axis=2)
                    fit=np.linalg.lstsq(d[l:h].reshape(-1,d.shape[2]),Y[l:h].ravel(),rcond=None)[0]
                    if flag:coef.append(fit[-1])
                    store.append(np.mean((Y[i]-d[i]@fit)**2))
            gain=100*(1-np.sqrt(np.mean(b)/np.mean(a)))
            if window=='fixed' and mode==validation=='target' and cap==90 and key=='H':assert abs(gain-.78631229)<1e-6
            out.append([mode,validation,cap,window,key,(raw[0,20:]>cap).sum(),np.median(cor(M[20:].T,Y[20:].T)),np.median(coef),gain,sum(np.array(b)<a)])
pd.DataFrame(out,columns='memory_pairs skill_pairs cap window base censored median_rho median_coef gain wins'.split()).to_csv('spring.csv',index=False,float_format='%.8g')
