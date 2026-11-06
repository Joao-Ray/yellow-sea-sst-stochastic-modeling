from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd
from src.evaluation.research_experiment import run_research_fold
from src.independent import load_inputs
from src.validation import frozen_means
O=Path(__file__).resolve().parent
cfg=json.loads(Path('configs/research.json').read_text());archive=pd.read_csv('data/processed/research/predictions.csv',parse_dates=['date'],float_precision='round_trip');rows=[]
for domain in cfg['domains']:
 s=pd.read_csv(f'data/processed/research/{domain}_daily.csv',parse_dates=['date'],index_col='date',float_precision='round_trip').sst_observed_celsius.astype(np.float32)
 for fold in cfg['folds']:
  result=run_research_fold(s,fold,cfg)['predictions']
  for (model,h,split),q in result.groupby(['model','horizon_days','split']):
   a=archive[(archive.domain==domain)&(archive.fold==fold['name'])&(archive.model==model)&(archive.horizon_days==h)&(archive.split==split)].sort_values('date');q=q.sort_values('date')
   assert np.array_equal(a.date.values,q.date.values)
   delta=q.predicted_sst_celsius.values-a.predicted_sst_celsius.values
   rows.append(dict(phase='research',domain=domain,fold=fold['name'],model=model,horizon_days=h,split=split,n_predictions=len(q),max_abs_prediction_difference=float(abs(delta).max()),within_tolerance=bool(np.all(abs(delta)<=1e-10)),training_status='refit + original selection + calibration from archived float32 daily aggregate'))
  print(domain,fold['name'],max(r['max_abs_prediction_difference'] for r in rows),flush=True)
_,frozen,_,regional=load_inputs(Path('paper/independent/frozen_protocol.json'))
a=pd.read_csv('data/processed/validation/predictions.csv',parse_dates=['date'],float_precision='round_trip')
for h in [1,7,30]:
 pp=frozen_means(regional,frozen,h)
 for name,p in pp.items():
  q=a[(a.horizon_days==h)&(a.model==name)].sort_values('date');d=p.loc[pd.DatetimeIndex(q.date)].values-q.predicted_sst_celsius.values
  rows.append(dict(phase='validation',domain='yellow_bohai',fold='2026-Jan-Aug',model=name,horizon_days=h,split='test',n_predictions=len(q),max_abs_prediction_difference=float(abs(d).max()),within_tolerance=bool(np.all(abs(d)<=1e-10)),training_status='stored coefficients replay; no refit'))
pd.DataFrame(rows).to_csv(O/'research_refit_prediction_checks.csv',index=False)
print('Done',len(rows),'max',max(r['max_abs_prediction_difference'] for r in rows))
