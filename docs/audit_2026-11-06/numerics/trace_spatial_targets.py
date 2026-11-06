"""Post-result diagnostic of the observed target-side divergence; no new scores."""
import json,hashlib,copy
from pathlib import Path
import numpy as np
import pandas as pd
from src.models.spatial_benchmarks import load_spatial,project_modes,tree_features,shift
from src.models.seasonal import seasonal_design
from src.publication import read_fields
P=Path('docs/audit_2026-11-06/numerics')
p=json.loads((P/'spatial_protocol.json').read_text());cfg=json.loads(Path('configs/publication.json').read_text());f=json.loads(Path('paper/validation/frozen_protocol.json').read_text())
dates,values,weights,*_=read_fields(cfg,f);values=values.astype(float);s0=load_spatial('paper/submission/results/spatial_parameters.json');_,_,sc0=project_modes(values,dates,s0)
def h(a):
 a=np.ascontiguousarray(a);return hashlib.sha256(a.tobytes()+str(a.dtype).encode()+str(a.shape).encode()).hexdigest()
rows=[]; arrays={}
for variant in p['variants']:
 s=copy.deepcopy(s0)
 if variant.startswith('single_intercept'):s.coefficients[0,0]=np.nextafter(s.coefficients[0,0],np.inf if variant.endswith('positive') else -np.inf)
 if variant.startswith('all_intercepts'):s.coefficients[0]=np.nextafter(s.coefficients[0],np.inf if variant.endswith('positive') else -np.inf)
 if variant=='equivalent_seasonal_sum':
  mat=seasonal_design(dates,s.origin,s.harmonics,s.trend);cycle=np.zeros(values.shape)
  for j in range(mat.shape[1]):cycle+=mat[:,j,None]*s.coefficients[j,None,:]
  sc=(values-cycle)@(np.sqrt(s.weights)[:,None]*s.basis)
 else:_,_,sc=project_modes(values,dates,s)
 for horizon in p['horizons']:
  x=tree_features(sc,dates,horizon,[0,1,6,13]);x0=tree_features(sc0,dates,horizon,[0,1,6,13]);y=sc-shift(sc,horizon);y0=sc0-shift(sc0,horizon);train=(dates<='2019-12-31')&np.isfinite(x).all(1)&np.isfinite(y).all(1)
  train_y=y[train];train_y0=y0[train];z=(train_y-train_y.mean(0))/train_y.std(0);z0=(train_y0-train_y0.mean(0))/train_y0.std(0);diff=z-z0;ix=np.argwhere(diff!=0)
  arrays[f'{variant}__h{horizon}__y_standardized']=z
  if variant=='current_refit':
   arrays[f'h{horizon}__X_float32']=x[train].astype('float32');arrays[f'h{horizon}__dates']=dates[train].strftime('%Y-%m-%d').to_numpy(dtype='U10')
  rows.append({'variant':variant,'horizon_days':horizon,'n_training':int(train.sum()),'float32_training_features_identical':bool(np.array_equal(x[train].astype('float32'),x0[train].astype('float32'))),'training_target_changed_values':int(np.count_nonzero(train_y-train_y0)),'training_target_max_difference':float(np.max(abs(train_y-train_y0))),'standardized_training_target_changed_values':int(np.count_nonzero(diff)),'standardized_training_target_max_difference':float(np.max(abs(diff))),'current_standardized_target_sha256':h(z0),'variant_standardized_target_sha256':h(z),'first_differences':[{'training_date':str(dates[train][i].date()),'mode_index':int(j),'current_hex':float(z0[i,j]).hex(),'variant_hex':float(z[i,j]).hex()} for i,j in ix[:6]]})
(P/'spatial_training_target_trace.json').write_text(json.dumps({'scope':'Post-result trace of predetermined variants, no new scores or model selection. Shows where the deliberate numerical perturbations entered training; does not identify the historical environment cause.','rows':rows},indent=2)+'\n')
np.savez_compressed(P/'spatial_training_target_arrays.npz',**arrays)
print('saved',len(rows),'traces and exact normalized target arrays')
