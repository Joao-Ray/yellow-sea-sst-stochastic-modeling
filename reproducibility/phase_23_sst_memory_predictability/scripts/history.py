import pandas as pd,numpy as np
from pathlib import Path
D=Path('../phase_01_audit/logs')
a=pd.read_csv(D/'fold_yearly_metrics.csv');a=a[a.domain.eq('iho_yellow_sea')].pivot(index='year',columns=['horizon_days','model'],values='rmse')
rows=[]
for h,m in [(1,'ridge_harmonic_trend'),(7,'ar_harmonic_trend'),(30,'ar_harmonic_trend')]:
 for y,v in ((1-a[h,m]/a[h,'persistence'])*100).items():rows.append(['regional folds',y,h,m,'AP',v])
d=pd.read_csv(D/'frozen.csv')
for r in d[d.model!='persistence'].itertuples():rows.append(['regional Jan-Aug',2026,r.horizon_days,r.model,'AP',100*r.rmse_skill_vs_persistence])
a=pd.read_csv(D/'night_mse.csv',header=[0,1],index_col=0,parse_dates=True)['30']
for y,g in [(0,a),*a.groupby(a.index.year)]:
 for label,x in [('all',g),('JJA',g[g.index.month.isin([6,7,8])])]:
  for m in ['grid_anomaly_persistence','eof_ar_increments']:
   rows.append(['AMSR2 night '+label,y,30,'tree',m,100*(1-np.sqrt(x.eof_extra_trees.mean()/x[m].mean()))])
pd.DataFrame(rows,columns='sample year_zero_pooled lead model baseline gain_pct'.split()).to_csv('historical_review/EXISTING_EXPERIMENT_RESULTS.csv',index=False)
for name,pat in [('DATA','nc|npz|csv'),('MODEL','py|ipynb')]:
 files=pd.read_csv('../phase_22_unified_audit/DATA_PROVENANCE_MATRIX.csv')
 files[files.path.str.contains(r'\.('+pat+')$')].to_csv('historical_review/EXISTING_'+name+'_INVENTORY.csv',index=False)
