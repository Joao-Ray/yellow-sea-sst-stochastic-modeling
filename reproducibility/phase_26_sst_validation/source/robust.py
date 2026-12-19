"""Conditional rank prediction and exact decomposition of shelf-wide Spearman correlation."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
O=Path(__file__).resolve().parent.parent/'analysis'
f=np.load(O/'fields.npz')
years=f['years']
assert list(years)==list(range(1996,2026)) and f['lead'][2]==7
r=pd.read_csv(O/'geography.csv').region.to_numpy()
names=['Bohai','North','South','Basin']
def rank(a):return (rankdata(a,axis=-1)-.5)/a.shape[-1]-.5
def rm(a):return np.sqrt(np.mean(a*a))
M,Y,L=f['memory'],f['skill'][:,2],f['training'][:,2]
decomp=[];results=[];details=[];acc=[]
for i in range(20,30):
 x,y=rank(M[i]),rank(Y[i]);den=np.linalg.norm(x)*np.linalg.norm(y)
 terms=[]
 for k in range(3):
  a,b=x[r==k],y[r==k]
  terms.append((a-a.mean())@(b-b.mean())/den)
 between=sum(np.sum(r==k)*x[r==k].mean()*y[r==k].mean() for k in range(3))/den
 total=x@y/den
 assert abs(sum(terms)+between-total)<1e-12
 decomp.append([years[i],*terms,between,sum(terms),total])
dd=pd.DataFrame(decomp,columns=['year','Bohai','North','South','between','within','total'])
dd.to_csv(O/'decomposition.csv',index=False);print(dd.round(3).to_string(index=False))
base=pd.read_csv(O/'increment.csv').query('lead==7')
for j,reg in enumerate(names):
 mask=r==j if j!=3 else r>=0
 y,m,l=[rank(z[:,mask]) for z in [Y,M,L]]
 h=np.zeros_like(y)
 for i in range(2,30):h[i]=y[:i-1].mean(axis=0)
 for method in ['H','HL']:
  x=np.stack([h] if method=='H' else [h,l],axis=-1)
  xm=np.concatenate([x,m[:,:,None]],axis=-1)
  for setting in ['frozen','expanding','last10','last5','fixed2006','fixed2010']+['omit'+str(v) for v in years[5:19]]:
   pair=[]
   for i in range(20,30):
    end=i-1 if setting in ['expanding','last10','last5'] else 19
    start={'last10':end-10,'last5':end-5,'fixed2006':10,'fixed2010':14}.get(setting,5)
    ids=np.arange(start,end)
    if setting.startswith('omit'):ids=ids[years[ids]!=int(setting[4:])]
    assert years[ids].max()<=years[i]-2
    e=[]
    for a in [x,xm]:
     w=np.linalg.lstsq(a[ids].reshape(-1,a.shape[-1]),y[ids].ravel(),rcond=None)[0]
     pred=a[i]@w
     e.append(pred-y[i])
    pair.append(e)
   e0,e1=np.stack(pair,axis=1)
   gain=100*(1-rm(e1)/rm(e0))
   if setting in ['frozen','expanding']:
    row=base[(base.region==reg)&(base.base==method)].iloc[0]
    assert abs(gain-row['gain' if setting=='frozen' else 'expanding'])<1e-9
   results.append([reg,method,setting,rm(e0),rm(e1),gain,rm(y[20:]),np.sum((e0**2).mean(1)>(e1**2).mean(1))])
   if setting=='frozen':
    change=e1-e0
    cost=np.mean(change**2);alignment=-2*np.mean(e0*change)
    assert np.isclose(rm(e0)**2-rm(e1)**2,alignment-cost)
    details.append([reg,method,alignment,cost,alignment-cost,alignment/(2*cost)])
df=pd.DataFrame(results,columns='region baseline training rmse0 rmse1 gain neutral_rmse wins'.split())
df.to_csv(O/'robustness.csv',index=False)
print(df[~df.training.str.startswith('omit')].pivot(index=['region','baseline'],columns='training',values='gain').round(3))
print(df[df.training.str.startswith('omit')].groupby(['region','baseline']).gain.agg(['min','max']).round(3))
dt=pd.DataFrame(details,columns='region baseline alignment cost difference diagnostic_scale'.split())
dt.to_csv(O/'error_components.csv',index=False);print(dt)
