"""Post hoc checks using predictions alone to set the scale, and paired spatial reweighting."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
df=pd.read_csv('predictions.csv',float_precision='round_trip')
def rank(x):return (rankdata(x,axis=-1)-.5)/x.shape[-1]-.5
rows=[];bounds=[]
for yr,u in df.groupby('year'):
    raw=u[list('HTI')].values.T
    P=rank(raw);Y=rank(u.skill)
    assert np.allclose(u.Y,Y)
    tile=(u.lon//1)*100+u.lat//1
    t=np.unique(tile)
    blocks=np.random.default_rng(2801).multinomial(len(t),np.ones(len(t))/len(t),5000)
    w=blocks[:,np.searchsorted(t,tile)]
    w=w/w.sum(1,keepdims=True)
    def cov(x,y):return w@(x*y)-(w@x)*(w@y)
    r=np.column_stack([cov(x,Y)/np.sqrt(cov(x,x)*cov(Y,Y)) for x in P])
    for i,k in enumerate('HTI'):
        rho=np.corrcoef(P[i],Y)[0,1]
        a=(P[i]-Y)**2
        lo,hi=np.percentile(r[:,i]-r[:,0],[2.5,97.5])
        rows.append([yr,k,rho,a.mean()**.5,(P[i]**2).mean()**.5,lo,hi])
result=pd.DataFrame(rows,columns='year model rho reranked_rmse reranked_sd diff_lo diff_hi'.split())
orig=pd.read_csv('scores.csv')
np.testing.assert_allclose(result.rho,orig.rho,atol=1e-12)
print(result.tail(3))
result.to_csv('ranking.csv',index=False)
