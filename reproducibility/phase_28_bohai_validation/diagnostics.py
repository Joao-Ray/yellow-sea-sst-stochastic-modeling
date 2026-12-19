"""Post-review diagnostics. Keep all pre-specified forecasts and thresholds unchanged."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
root=Path('../phase_27_seasonal_physics')
f=np.load(root/'spring_fields.npz')
a,b=f['fields']
cells=f['cell']
def rank(x):
    return (rankdata(x,axis=-1)-.5)/x.shape[-1]-.5
Y=rank(a[1])
d=pd.read_csv('predictions.csv',float_precision='round_trip')
last=d.query('year==2026')
assert np.array_equal(cells,last.cell)
M=rank(np.vstack([a[0],last.M_target]))
I=rank(np.vstack([b[0],last.M_inside]))
y=np.vstack([Y,last.Y])
hist=np.array([y[:j-1].mean(0) for j in range(2,len(y))])
# Integer ranks (including mid-rank ties) permit exact reconstruction without decimal rounding.
train=pd.DataFrame(dict(year=np.repeat(np.arange(1996,2027),len(cells)),cell=np.tile(cells,31),
    rank_skill=(y.ravel()+.5)*99+.5,rank_T=(M.ravel()+.5)*99+.5,rank_I=(I.ravel()+.5)*99+.5))
train.to_csv('inputs.csv',index=False,float_format='%.1f')
coefs=pd.read_csv('coefficients.csv',float_precision='round_trip')
for k,A in zip('HTI',[None,M,I]):
    X=hist[3:17,None] if A is None else np.stack([hist[3:17],A[5:19]],1)
    X=X.transpose(0,2,1).reshape(14*99,-1)
    beta=np.linalg.lstsq(X,y[5:19].ravel(),rcond=None)[0]
    np.testing.assert_allclose(beta,coefs.query('model==@k').iloc[0,1:].dropna().to_numpy(float))
    P=beta[0]*hist[18:]
    if A is not None:P+=beta[1]*A[20:]
    np.testing.assert_allclose(P.ravel(),d[k],atol=1e-12)
d['direct']=hist[18:].ravel()
summ=[]
for name,s in [('2016-2025',d[d.year<2026]),('2026',last.assign(direct=hist[-1]))]:
    err=lambda k:np.mean((s[k]-s.Y)**2)**.5
    for k in ['direct','H','T','I']:
        rho=np.mean([spearmanr(g[k],g.Y).statistic for _,g in s.groupby('year')])
        summ.append([name,k,err(k),100*(1-err(k)/err('direct')),rho])
table=pd.DataFrame(summ,columns=['period','model','rmse','gain_vs_direct','rho'])
table.to_csv('baseline.csv',index=False)
print(table)
o=np.load(sys.argv[1])
months=pd.to_datetime(o['months'])
m=o['mld'][:,cells]
rows=[]
for i,t in enumerate(months):
    if t.month not in [2,3,4,5]:continue
    v=pd.Series(m[i]).dropna()
    rows.append([t,len(v),v.mean(),v.min(),v.max(),v.mode().iloc[0],v.value_counts().iloc[0]])
out=pd.DataFrame(rows,columns=['date','n','mean_m','min_m','max_m','mode_m','mode_n'])
out.to_csv('mld_check.csv',index=False)
print(out[out.date.dt.month==5])
# Recalculate the flux and temperature-contrast comparison on identical cells only.
g=pd.read_csv('nodes.csv')
dist=(g.lat.values[:,None]-last.lat.to_numpy())**2+(g.lon.values[:,None]-last.lon.to_numpy())**2
idx=dist.argmin(0)
np.testing.assert_array_equal(np.bincount(idx),g.cells)
temp=(o['t0.494']-o['t9.573'])[:,cells]
mask=np.isfinite(temp).all(0)&(g.land.values[idx]==0)
count=np.bincount(idx[mask],minlength=len(g))
w=count[g.land==0]
# The two noncentral points cannot be recovered individually from daily.csv.
node=pd.read_csv(sys.argv[2],parse_dates=['date'])
node=node[node.date.dt.month.between(2,5)]
flux=node.pivot(index='date',columns=['lat','lon'],values='net')
cols=[flux.columns[np.argmin((flux.columns.get_level_values(0)-r.lat)**2+(flux.columns.get_level_values(1)-r.lon)**2)] for _,r in g.iterrows()]
z=flux[cols].to_numpy()@count/count.sum()
heat=pd.Series(z,index=flux.index).groupby(flux.index.year).sum()*.0864
delta=(temp[months.month==5]-temp[months.month==2])[:,mask].mean(1)
out=pd.DataFrame(dict(year=heat.index,cells=mask.sum(),net_MJ=heat.values,delta=delta))
out.to_csv('shared_grid.csv',index=False)
print(w,out,spearmanr(heat,delta))
# Sub-precision differences in apparently tied predictions can affect ranks.
rows=[]
for yr,s in d.groupby('year'):
    for k in ['direct','H','T','I']:
        rows.append([yr,k,s[k].nunique(),s[k].round(12).nunique(),spearmanr(s[k],s.Y).statistic,spearmanr(s[k].round(12),s.Y).statistic])
r=pd.DataFrame(rows,columns='year model unique merged_unique original rounded'.split())
r.to_csv('ties.csv',index=False)
print(r.tail(4),r.query('year<2026').groupby('model').rounded.mean())
