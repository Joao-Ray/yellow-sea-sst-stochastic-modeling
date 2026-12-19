"""Post hoc date-count check. Retain 92-k endings per historical spring for lag k."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
f=np.load('../phase_27_seasonal_physics/spring_fields.npz')
raw=f['fields']
T=np.load('../phase_26_sst_validation/source/daily.npz')['T'][:,f['cell']].astype(float)
dates=pd.date_range('1982-01-01','2025-12-31')
t=np.arange(len(T))/365.2425
a=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(T)),np.sin(a),np.cos(a),t-t.mean()]
rng=np.random.default_rng(2809)
reps=40
# Same offsets reused at each training expansion, independent by historical year.
offset=rng.integers(0,92,(reps,44))
mem=[]
for yr in range(1996,2026):
    n=dates.get_loc(str(yr)+'-03-01')-30
    Z=T-X@np.linalg.lstsq(X[:n],T[:n],rcond=None)[0]
    # 1982 lacks some winter origins. Both members of this comparison start in 1983.
    start=np.flatnonzero((dates.month==3)&(dates.day==1)&(dates.year>=1983)&(dates.year<yr))
    idx=start[:,None]+np.arange(92)
    x=Z[idx]
    m=np.full((reps+1,T.shape[1]),91)
    for k in range(1,91):
        y=Z[idx-k]
        # Condition 0 uses the last 92-k days. Others rotate the same length within each spring.
        begins=np.vstack([np.full(len(idx),k),offset[:,1:len(idx)+1]])
        # Circular selection indexes end dates only, lagged partners always use the continuous calendar.
        end=begins+92-k
        jj=np.arange(len(idx))[None,:]
        def total(v):
            sums=np.concatenate([np.zeros_like(v[:,:1]),v.cumsum(1)],axis=1)
            hi=sums[jj,end%92]+(end>=92)[...,None]*sums[:,92]
            return (hi-sums[jj,begins]).sum(1)
        N=len(idx)*(92-k)
        u,v=total(x),total(y)
        rho=(total(x*y)-u*v/N)/np.sqrt((total(x*x)-u*u/N)*(total(y*y)-v*v/N))
        m[(m>k)&(rho<=1/np.e)]=k
    mem.append(m)
def rank(x):
    return (rankdata(x,axis=-1)-.5)/x.shape[-1]-.5
Y=rank(raw[0,1])
H=np.zeros_like(Y)
for i in range(2,30):H[i]=Y[:i-1].mean(0)
def rmse(*xs):
    x=np.stack(xs,-1)
    beta=np.linalg.lstsq(x[5:19].reshape(-1,len(xs)),Y[5:19].ravel(),rcond=None)[0]
    return np.sqrt(((x[20:]@beta-Y[20:])**2).mean())
out=[]
for j,v in enumerate(np.stack(mem).transpose(1,0,2)):
    M=rank(v)
    r=[np.corrcoef(x,y)[0,1] for x,y in zip(M[20:],Y[20:])]
    out.append(['inside' if j==0 else 'rotated',j,(v[20:]==91).sum(),np.median(r),100*(1-rmse(H,M)/rmse(H))])
d=pd.DataFrame(out,columns=['selection','run','censored','median_rho','gain'])
d.to_csv('equal_count.csv',index=False)
print(d.iloc[0],d.iloc[1:].describe())
