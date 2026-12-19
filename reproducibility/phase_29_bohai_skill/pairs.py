import numpy as np,pandas as pd
p='../phase_28_bohai_validation/'
a=pd.read_csv(p+'predictions.csv')
x=pd.read_csv(p+'inputs.csv').pivot(index='year',columns='cell',values='rank_skill')
out=[]
for y,g in a.groupby('year'):
 g=g.copy()
 g['D']=((x.loc[:y-2,g.cell]-50)/99).mean().values
 i,j=np.triu_indices(len(g),1)
 def order(k):
  z=g[k].values.round(12)
  return np.sign(z[i]-z[j])
 t=order('Y'); valid=t!=0
 for k in 'DHTI':
  r=order(k)*t
  n=valid.sum(); ties=((r==0)&valid).sum();bad=(r<0).sum()
  out.append([y,k,n,ties,bad,100*(bad+.5*ties)/n,np.mean((g[k]-g.Y)**2)**.5])
b=pd.DataFrame(out,columns='year model pairs ties reversed loss_pct rmse'.split())
d=b.pivot(index='year',columns='model',values='loss_pct')
assert np.allclose(d.H,d.D) and b.pairs.eq(4851).all()
print(d.round(2),d.iloc[:-1].mean(),d.iloc[:-1].lt(d.D.iloc[:-1],axis=0).sum())
b.to_csv('pairs.csv',index=False)
