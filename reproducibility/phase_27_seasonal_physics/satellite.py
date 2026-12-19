"""Post hoc satellite check, every third spring day, with no seasonal refitting on AMSR2."""
from observations import get,q
import numpy as np
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import sys

if '--download' in sys.argv:
    jobs=[(d,True) for yr in [2023,2024,2025] for d in pd.date_range(f'{yr}-03-01',f'{yr}-05-31',freq='3D')]
    with ThreadPoolExecutor(6) as pool:
        log,parts=zip(*pool.map(get,jobs))
    pd.DataFrame(log,columns=['url','sha256','rows']).to_csv('spring_sources.csv',index=False)
    df=pd.DataFrame([r for rows in parts for r in rows],columns='date product cell pass temp'.split())
    df[df.cell.isin(q.index[q.region==0])].groupby(['date','cell']).temp.mean().to_csv('spring_obs.csv')

from scipy.stats import spearmanr,rankdata
obs=pd.read_csv('spring_obs.csv',parse_dates=['date'])
raw=np.load('../phase_26_sst_validation/source/daily.npz')
f=np.load('spring_fields.npz')
T=raw['T'][:,f['cell']].astype(float)
dates=pd.date_range('1982-01-01','2025-12-31')
t=np.arange(len(T))/365.2425
a=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(T)),np.sin(a),np.cos(a),t-t.mean()]
def rank(a):
    return (rankdata(a,axis=1)-.5)/a.shape[1]-.5
m=f['fields']
Y=rank(m[0,1])
H=np.zeros_like(Y)
for i in range(2,30):H[i]=Y[:i-1].mean(0)
def pred(*args):
    x=np.stack(args,-1)
    beta=np.linalg.lstsq(x[5:19].reshape(-1,len(args)),Y[5:19].ravel(),rcond=None)[0]
    return x@beta
P=[pred(H),pred(H,rank(m[0,0])),pred(H,rank(m[1,0]))]
rows=[]
for yr,z in obs.groupby(obs.date.dt.year):
    n=dates.get_loc(f'{yr}-03-01')-30
    C=X@np.linalg.lstsq(X[:n],T[:n],rcond=None)[0]
    samples=[]
    for cell,u in z.groupby('cell'):
        if len(u)<10:continue
        j=np.where(f['cell']==cell)[0].item()
        ix=dates.get_indexer(u.date)
        origin=T[ix-7,j]-C[ix-7,j]
        samples.append([cell,len(u),u.date.dt.month.nunique(),np.corrcoef(origin,u.temp-C[ix,j])[0,1],
                        np.corrcoef(origin,T[ix,j]-C[ix,j])[0,1],m[0,1,yr-1996,j],*[p[yr-1996,j] for p in P]])
    b=pd.DataFrame(samples,columns='cell dates months AMSR2 sampled_grid full_grid H target inside'.split())
    for cutoff in [10,15,20]:
        v=b[(b.dates>=cutoff)&(b.months==3)]
        for ref in ['AMSR2','sampled_grid','full_grid']:
            scores=[spearmanr(v[ref],v[k]).statistic if len(v)>=10 else np.nan for k in ['H','target','inside']]
            rows.append([yr,cutoff,len(v),ref,*scores])
pd.DataFrame(rows,columns='year cutoff cells reference H target inside'.split()).to_csv('spring_satellite.csv',index=False,float_format='%.7g')
