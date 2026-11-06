"""Run in isolated copy with explicit fixture files; no original repo imports."""
from pathlib import Path
import hashlib,json,platform,importlib.metadata
import numpy as np,pandas as pd
from src.evaluation.research_experiment import run_research_fold
cfg=json.loads(Path('configs/research.json').read_text())
s=pd.read_csv('audit_inputs/source_daily.csv',index_col='date',parse_dates=True,float_precision='round_trip').sst_observed_celsius.astype(np.float32)
expected=pd.read_csv('audit_inputs/expected.csv',parse_dates=['date'],float_precision='round_trip')
pred=run_research_fold(s,cfg['folds'][2],cfg)['predictions']
rows=[]
for (model,h,split),q in pred.groupby(['model','horizon_days','split']):
 old=expected[(expected.model==model)&(expected.horizon_days==h)&(expected.split==split)].sort_values('date');q=q.sort_values('date')
 assert np.array_equal(old.date.values,q.date.values)
 delta=q.predicted_sst_celsius.values-old.predicted_sst_celsius.values
 rows.append({'model':model,'horizon_days':h,'split':split,'n_predictions':len(q),'max_abs_difference':float(abs(delta).max()),'within_tolerance':bool(np.all(abs(delta)<=1e-10))})
Path('audit_outputs').mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv('audit_outputs/clean_empirical_results.csv',index=False)
Path('audit_outputs/clean_environment.json').write_text(json.dumps({'python':platform.python_version(),'packages':{x.metadata['Name']:x.version for x in importlib.metadata.distributions()},'explicit_input_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('audit_inputs').glob('*')},'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('src').rglob('*.py')},'scope':'Fresh installed environment and isolated source; one real Yellow-Bohai 2023-2025 fold, with eight models, training/selection/calibration from explicit archived daily aggregate; not fresh raw-data acquisition or complete whole-project reproduction.'},indent=2)+'\n')
print('fresh-env empirical comparisons',len(rows),'max',max(r['max_abs_difference'] for r in rows))
