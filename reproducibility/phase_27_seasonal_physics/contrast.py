"""Post hoc paired definition contrast for Bohai spring, fixed skill dates."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata,spearmanr
f=np.load('spring_fields.npz')
a,b=f['fields']
q=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').iloc[f['cell']]
def rank(a):
    return (rankdata(a,axis=1)-.5)/a.shape[1]-.5
Y=rank(a[1])
H=np.zeros_like(Y)
for i in range(2,30):H[i]=Y[:i-1].mean(0)
def forecast(*args):
    x=np.stack(args,-1)
    coef=np.linalg.lstsq(x[5:19].reshape(-1,len(args)),Y[5:19].ravel(),rcond=None)[0]
    return x[20:]@coef
P=[forecast(H),forecast(H,rank(a[0])),forecast(H,rank(b[0]))]
e=np.stack([(p-Y[20:])**2 for p in P])
rng=np.random.default_rng(2712)
t=(q.lon//1*100+q.lat//1).values
keys=np.unique(t)
w=rng.multinomial(len(keys),np.ones(len(keys))/len(keys),size=5000)
starts=rng.integers(0,10,(5000,5))
draw=np.stack([starts,(starts+1)%10],2).reshape(5000,10)
def gains(v):
    d=100*(1-np.sqrt(v[1:]/v[0]))
    return [*d,d[0]-d[1]]
stat=gains(e.sum((1,2)))
errors=np.stack([e[:,:,t==k].sum(2) for k in keys],2)
sample=gains((errors[:,draw].sum(2)*w).sum(2))
u=pd.DataFrame(np.c_[stat,np.percentile(sample,[2.5,97.5],axis=1).T],columns=['estimate','lower','upper'])
u.insert(0,'comparison',['target','inside','gap_pp'])
u.to_csv('contrast.csv',index=False)
panel=pd.read_csv('panel.csv.gz').query('region=="Bohai"')
rows=[]
for j,year in enumerate(range(2016,2026)):
    current=panel[panel.year==year]
    v=current[current.season=='MAM'].sort_values('cell')
    winter=current[current.season=='DJF'].sort_values('cell')
    assert np.allclose(v.memory,a[0,j+20]) and np.allclose(v.HM,P[1][j])
    for name,arr in [('target',a[0,j+20]),('inside',b[0,j+20])]:
        rows.append([year,name,np.median(arr),spearmanr(arr,v.skill).statistic,spearmanr(arr,winter.memory).statistic,
                     np.mean((P[0][j]-Y[j+20])**2),np.mean((P[1+(name=='inside')][j]-Y[j+20])**2)])
pd.DataFrame(rows,columns='year mode days rho_skill rho_winter mse_H mse_HM'.split()).to_csv('winter_link.csv',index=False)
# Annual Spearman scores, paired changes with original ranks held fixed.
def unit(v):
    z=rank(v)
    return z/np.sqrt((z*z).sum(1,keepdims=True))
target=unit(Y[20:])
forecasts=np.stack([unit(p) for p in P])
scores=(forecasts*target).sum(2)
df=pd.DataFrame(scores.T,columns=['H','target','inside'])
df.insert(0,'year',np.arange(2016,2026))
for name in ['target','inside']:df['delta_'+name]=df[name]-df.H
df.to_csv('ordering.csv',index=False)
def tile_sum(v):
    return np.stack([v[:,:,t==k].sum(2) for k in keys],2)
def resample(v):
    return np.einsum('myk,bk->mby',tile_sum(v),w)
def cc(x,y):
    n=w@np.array([(t==k).sum() for k in keys])
    def dev(a,b):return resample(a*b)-resample(a)*resample(b)/n[None,:,None]
    return dev(x,y)/np.sqrt(dev(x,x)*dev(y,y))
cr=cc(forecasts,target[None,:,:])
yr=np.take_along_axis(cr,draw[None,:,:],axis=2).mean(2)
vals=np.vstack([yr,yr[1:]-yr[0]])
out=pd.DataFrame(np.c_[df.iloc[:,1:].mean(),np.percentile(vals,[2.5,97.5],axis=1).T],
                 index=df.columns[1:],columns=['mean','lo','hi'])
out.to_csv('ordering_blocks.csv')
print(out)
