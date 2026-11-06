from pathlib import Path
import json,hashlib,time
import pandas as pd
import numpy as np
import joblib
from src.anomaly_transfer import inputs,config
from src.models.anomaly_transfer import design,decode
from src.models.process_transfer import fit_increment
P=Path('docs/audit_2026-11-06/numerics');s,w,dig=inputs();c=config();archive=joblib.load('data/processed/anomaly_transfer/models.joblib');old=pd.read_csv('data/processed/anomaly_transfer/predictions.csv',parse_dates=['date'],float_precision='round_trip');rows=[]
for h in [1,7,30]:
 fitted={};designs={}
 for d in s:
  ss=s[d].loc[:c['forcing_end']];ww=w[d].reindex(ss.index);dd=design(ss,ww,archive['climates'][d],'seasonal_anomaly',h,'sst_heat_wind');designs[d]=dd;key=f'seasonal_anomaly__trees__sst_heat_wind__h{h}__{d}';am=archive['models'][key];fitted[d]=fit_increment(*dd,'trees',am.hyperparameter,c['train_end'],c['random_seed'],c['tree_estimators'])
 for d,mode,m in [('yellow_bohai','source_local',fitted['yellow_bohai']),('northern_ecs','destination_local',fitted['northern_ecs']),('northern_ecs','source_transfer',fitted['yellow_bohai'])]:
  x,o,_=designs[d];prediction=decode(m.predict(x,o),archive['climates'][d],'seasonal_anomaly').loc['2023-01-01':'2025-12-31'];q=old.loc[old.domain.eq(d)&old.fitting.eq(mode)&old.family.eq('trees')&old.representation.eq('seasonal_anomaly')&old.group.eq('sst_heat_wind')&old.horizon_days.eq(h)&old.period.eq('2023-2025')].set_index('date').reindex(prediction.index);delta=prediction-q.predicted
  am=archive['models'][f'seasonal_anomaly__trees__sst_heat_wind__h{h}__'+('yellow_bohai' if mode=='source_transfer' else d)]
  top=sum(any(not np.array_equal(getattr(a.tree_,k),getattr(b.tree_,k)) for k in ['feature','threshold','children_left','children_right','value']) for a,b in zip(am.fitted.estimators_,m.fitted.estimators_))
  rows.append({'domain':d,'fitting':mode,'horizon_days':h,'period':'2023-2025','group':'sst_heat_wind','representation':'seasonal_anomaly','n_days':len(q),'max_abs_prediction_difference':float(abs(delta).max()),'n_diff_over_1e_10':int((abs(delta)>1e-10).sum()),'tree_array_different_count':int(top),'rmse_archive':float(np.sqrt(np.mean((q.predicted-q.observed)**2))),'rmse_diagnostic':float(np.sqrt(np.mean((prediction-q.observed)**2)))})
 print('done',h,flush=True)
pd.DataFrame(rows).to_csv(P/'archive_climate_retrain.csv',index=False)
(P/'archive_climate_retrain_summary.json').write_text(json.dumps({'plan_sha256':hashlib.sha256((P/'archive_climate_retrain_plan.json').read_bytes()).hexdigest(),'n_fits':6,'n_prediction_comparisons':9,'all_within_1e_10':all(r['n_diff_over_1e_10']==0 for r in rows),'maximum_prediction_difference':max(r['max_abs_prediction_difference'] for r in rows),'scope':'Targeted diagnosis using archived preprocessing state, not full preprocessing reconstruction.'},indent=2)+'\n')
print(rows,flush=True)
