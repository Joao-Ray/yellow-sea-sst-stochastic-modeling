"""Apply the archived H, T and I rules without tuning. Also emit origin and background for reference checks."""
import hashlib,sys,subprocess
from pathlib import Path
import netCDF4 as nc
import pandas as pd
import numpy as np
from scipy.stats import rankdata,spearmanr
p26=Path('../phase_26_sst_validation')
p27=Path('../phase_27_seasonal_physics')
q=pd.read_csv(p26/'analysis/geography.csv').query('region==0')
old=np.load(p27/'spring_fields.npz')
assert np.array_equal(q.index,old['cell'])
cache=Path(sys.argv[1])
cache.mkdir(exist_ok=True,parents=True)
file=cache/'full26.nc'
url='https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.day.mean.2026.nc'
if not file.exists():subprocess.run(['curl','-fsSL','--retry','2',url,'-o',file],check=True)
dates=pd.date_range('1982-01-01','2026-05-31')
with nc.Dataset(file) as d:
    selected=dates[dates.year==2026]
    assert all(str(x)[:10]==str(y.date()) for x,y in zip(nc.num2date(d['time'][:len(selected)],d['time'].units),selected))
    y,x=[pd.Index(d[k][:]).get_indexer(q[k]) for k in ['lat','lon']]
    assert min(y.min(),x.min())>=0
    a=d['sst'][:len(selected),y.min():y.max()+1,x.min():x.max()+1][:,y-y.min(),x-x.min()].filled(np.nan)
assert a.shape==(151,99) and np.isfinite(a).all() and a.min()>-3 and a.max()<40
pd.DataFrame([[url,hashlib.sha256(file.read_bytes()).hexdigest(),hashlib.sha256(a.astype('<f4').tobytes()).hexdigest()]],
             columns=['url','container','cell_float32']).to_csv('oisst_source.csv',index=False)
T=np.vstack([np.load(p26/'source/daily.npz')['T'][:,q.index],a]).astype(float)
t=np.arange(len(T))/365.2425
z=2*np.pi*t[:,None]*np.arange(1,7)
X=np.c_[np.ones(len(T)),np.sin(z),np.cos(z),t-t.mean()]
def corr(x,y):
    x=x-x.mean(0);y=y-y.mean(0)
    return (x*y).sum(0)/np.sqrt((x*x).sum(0)*(y*y).sum(0))
def rank(a):return (rankdata(a,axis=-1)-.5)/a.shape[-1]-.5
spring=dates.month.isin([3,4,5])
test=np.flatnonzero(spring&(dates.year==2026))
n=test[0]-30
train=np.flatnonzero(spring&(np.arange(len(T))<n))
def anomalies(n):
    bg=X@np.linalg.lstsq(X[:n],T[:n],rcond=None)[0]
    return bg,T-bg
C,Z=anomalies(n)
def memory(strict):
    m=np.full(99,91)
    for k in range(1,91):
        v=train[train>=k]
        if strict:v=v[spring[v-k]]
        m[(m>k)&(corr(Z[v-k],Z[v])<=1/np.e)]=k
    return m
prev=old['fields']
M=np.vstack([prev[0,0],memory(False)])
I=np.vstack([prev[1,0],memory(True)])
Yprior=rank(prev[0,1])
H=np.zeros_like(M,dtype=float)
for j in range(2,len(H)):H[j]=Yprior[:j-1].mean(0)
coefs=[]
def model(name,*items):
    x=np.stack(items,-1)
    beta=np.linalg.lstsq(x[5:19].reshape(-1,len(items)),Yprior[5:19].ravel(),rcond=None)[0]
    coefs.append([name,*beta])
    return x@beta
P=np.stack([model('H',H),model('T',H,rank(M)),model('I',H,rank(I))])
pd.DataFrame(coefs,columns=['model','history','memory']).to_csv('coefficients.csv',index=False)
Y=rank(np.vstack([prev[0,1],corr(Z[test-7],Z[test])]))
assert np.allclose(Yprior,Y[:-1])
def gain(v):return 100*(1-np.sqrt(v/v[0]))
e=(P-Y)**2
np.testing.assert_allclose(gain(e[:,20:30].mean((1,2)))[1:],pd.read_csv(p27/'contrast.csv').estimate[:2],atol=1e-8)
blocks=(q.lat//1+100*(q.lon//1)).to_numpy()
keys=np.unique(blocks)
w=np.random.default_rng(2801).multinomial(len(keys),np.ones(len(keys))/len(keys),5000)
def ci(u):
    z=np.stack([u[:,blocks==k].sum(1) for k in keys],1)
    return np.percentile(gain(z@w.T),[2.5,97.5],axis=1)
rows=[];maps=[]
for yr in range(2016,2027):
    j=yr-1996
    ix=np.where(spring&(dates.year==yr))[0]
    C,Z=anomalies(ix[0]-30)
    skill=corr(Z[ix-7],Z[ix])
    np.testing.assert_allclose(rank(skill),Y[j])
    np.savez_compressed(cache/f'origin{yr}.npz',dates=dates[ix].values,origin=Z[ix-7],bg=C[ix],target=Z[ix])
    out=q[['lon','lat','depth','km']].copy()
    out['year']=yr;out['M_target']=M[j];out['M_inside']=I[j];out['skill']=skill;out['Y']=Y[j]
    lo,hi=ci(e[:,j])
    for i,key in enumerate('HTI'):
        out[key]=P[i,j]
        rows.append([yr,key,np.sqrt(e[i,j].mean()),gain(e[:,j].mean(1))[i],lo[i],hi[i],spearmanr(Y[j],P[i,j]).statistic])
    maps.append(out)
pd.concat(maps).rename_axis('cell').to_csv('predictions.csv',float_format='%.12g')
r=pd.DataFrame(rows,columns='year model rmse gain lower upper rho'.split())
r.to_csv('scores.csv',index=False)
print(r.tail(3),coefs,flush=True)
