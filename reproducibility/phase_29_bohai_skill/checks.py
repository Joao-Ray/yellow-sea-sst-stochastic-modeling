"""Post-review sensitivities, no changes to trained models."""
import numpy as np,pandas as pd
from scipy.stats import spearmanr
p='../phase_28_bohai_validation/'
pred=pd.read_csv(p+'predictions.csv')
x=pd.read_csv(p+'inputs.csv').pivot(index='year',columns='cell',values='rank_skill')
a=pd.read_csv('pairs.csv').pivot(index='year',columns='model',values='loss_pct')
for y,g in pred.groupby('year'):
 z=((x.loc[:y-1,g.cell]-50)/99).mean().values.round(12)
 i,j=np.triu_indices(len(g),1)
 t=np.sign(g.Y.values[i]-g.Y.values[j])*np.sign(z[i]-z[j])
 a.loc[y,'D_recent']=50*(1-t.mean())
 a.loc[y,'recent_mse']=np.mean((z-g.Y.values)**2)
 a.loc[y,'recent_rho']=spearmanr(z,g.Y).statistic
for k in ['T','I']:
 for ref in ['D','D_recent']:
  d=(a[ref]-a[k]).iloc[:10]
  a.loc[d.index,k+'_vs_'+ref+'_delete']=(d.sum()-d)/9
a.to_csv('sensitivity.csv')
print(a.iloc[:10].agg(['mean','min','max']).T,a.iloc[-1].dropna())
u=pd.read_csv(p+'reference_cells.csv').query('year==2026 and source=="multi"').merge(pred[['year','cell','H','T']],on=['year','cell'])
assert len(u)==18 and u.days.sum()==561
for k in ('external','matched','skill'):
 def gap(w):
  return spearmanr(w.H,w[k]).statistic-spearmanr(w['T'],w[k]).statistic
 u['H_T_without_'+k]=[gap(u.drop(i)) for i in u.index]
print(u.iloc[:,-3:].agg(['min','max']))
u.to_csv('satellite18.csv',index=False)
e=pd.read_csv('annual.csv')
print(spearmanr(e.sal,e.density),spearmanr(e.stress,e.sal))
assert np.array_equal(e.sal.rank(),e.density.rank())
