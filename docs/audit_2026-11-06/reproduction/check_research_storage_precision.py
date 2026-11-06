"""Diagnostic after failed strict CSV-score check; original failure retained."""
from pathlib import Path
import numpy as np,pandas as pd
OUT=Path(__file__).resolve().parent
p=pd.read_csv('data/processed/research/predictions.csv',float_precision='round_trip');p=p[p.split.eq('test')].copy();p['year']=pd.to_datetime(p.date).dt.year
rows=[]
for name,extra in [('metrics.csv',[]),('yearly_metrics.csv',['year'])]:
 m=pd.read_csv('data/processed/research/'+name,float_precision='round_trip')
 keys=['domain','fold','horizon_days','model']+extra
 groups={key:q for key,q in p.groupby(keys)}
 for _,r in m.iterrows():
  q=groups[tuple(r[c] for c in keys)]
  observed=q.observed_sst_celsius.to_numpy().astype(np.float32)
  predicted=q.predicted_sst_celsius.to_numpy()
  e=predicted-observed.astype(float)
  # Raw persistence is the only native float32 predictor; original bias used
  # pandas arithmetic in native dtype; regression_metrics always cast to float64.
  eb=predicted.astype(np.float32)-observed if r.model=='raw_persistence' else e
  values={'rmse':float(np.sqrt(np.mean(e**2))),'mae':float(np.mean(abs(e))),'bias_celsius':float(np.mean(eb))}
  diff={k:abs(v-r[k]) for k,v in values.items()}
  rows.append({'file':name,**{k:r[k] for k in keys},'max_difference':max(diff.values()),**{'difference_'+k:v for k,v in diff.items()},'within_original_tolerance':max(diff.values())<=1e-10})
pd.DataFrame(rows).to_csv(OUT/'research_storage_diagnostic.csv',index=False)
print(pd.DataFrame(rows).groupby('file')[['max_difference','within_original_tolerance']].agg(['min','max','sum']))
