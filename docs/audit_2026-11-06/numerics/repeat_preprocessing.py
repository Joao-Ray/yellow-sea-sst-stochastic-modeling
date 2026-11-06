import json,hashlib
from pathlib import Path
import numpy as np
from src.anomaly_transfer import inputs,config
from src.models.anomaly_transfer import fit_climate,design
P=Path('docs/audit_2026-11-06/numerics');cfg=config()
def h(a):
 a=np.ascontiguousarray(a);return hashlib.sha256(a.tobytes()+str(a.dtype).encode()+str(a.shape).encode()).hexdigest()
rows=[];first={}
for repeat in range(3):
 s,w,dig=inputs()
 for d in s:
  c=fit_climate(s[d],w[d],cfg['train_end'])
  arrays={'climate_coefficients':np.array(c.sst_cycle.coefficients),'climate_scale':np.array([c.sst_scale])}
  for group in cfg['feature_groups']:
   end=cfg['date_end'] if group=='sst' else cfg['forcing_end'];ss=s[d].loc[:end];ww=w[d].reindex(ss.index)
   for horizon in cfg['horizons']:
    x,o,state=design(ss,ww,c,'seasonal_anomaly',horizon,group);arrays[f'features_{group}_h{horizon}']=x.to_numpy()
  for name,a in arrays.items():
   k=d+'__'+name
   if repeat==0:first[k]=a.copy()
   f=first[k];valid=np.isfinite(f)&np.isfinite(a);delta=np.abs(f[valid]-a[valid]);rows.append({'repeat':repeat,'domain':d,'stage':name,'sha256':h(a),'equal_to_first':h(a)==h(f),'max_abs_difference':float(delta.max(initial=0))})
(P/'preprocessing_repeats.json').write_text(json.dumps({'rows':rows,'all_equal':all(r['equal_to_first'] for r in rows),'plan_sha256':hashlib.sha256((P/'preprocessing_repeat_plan.json').read_bytes()).hexdigest()},indent=2)+'\n')
print('all equal',all(r['equal_to_first'] for r in rows))
