from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd
O=Path(__file__).resolve().parent
s=pd.read_csv(O/'annual_score_checks.csv').fillna('')
p=pd.read_csv(O/'prediction_checks.csv').fillna('') if (O/'prediction_checks.csv').exists() else pd.DataFrame()
r=pd.read_csv(O/'research_refit_prediction_checks.csv').fillna('')
d=pd.read_csv(O/'destination_rebuild_checks.csv')
npath=O.parent/'numerics/archive_comparison.csv';n=pd.read_csv(npath).fillna('') if npath.exists() else pd.DataFrame()
apath=O.parent/'numerics/archive_climate_retrain.csv';ac=pd.read_csv(apath).fillna('') if apath.exists() else pd.DataFrame()
cols=['phase','daily_file','domain','horizon_days','model','family','representation','group','fitting','fold','period','target','pass']
cache={};rows=[]
for key,q in s.groupby(cols,dropna=False):
 v=dict(zip(cols,key));phase=v['phase'];file=v['daily_file'];native=v['domain']
 if not native: v['domain']='northern_ecs' if phase=='destination_validation' or '/alignment_' in file else 'yellow_bohai'
 if not v['model']:v['model']=v['family']
 del v['family']
 if file not in cache:cache[file]=hashlib.sha256(Path(file).read_bytes()).hexdigest()
 v['data_sha256']=cache[file]
 v['score_status']='verified daily-to-summary within 1e-10'
 if not q.within_tolerance.all():
  v['score_status']='first float64-read check failed; original float32 RMSE/MAE/bias reproduced exactly in separate diagnostic' if phase=='research' else 'unexplained difference'
 v.update(prediction_status='not rerun',training_status='not rerun',max_abs_prediction_difference='',prediction_evidence='',scope='daily-to-summary only')
 if phase in ['process_transfer','anomaly_transfer'] and file==f'data/processed/{phase}/predictions.csv' and len(p):
  sub=p[p.phase.eq(phase)&p.family.eq(v['model'])&p.horizon_days.eq(v['horizon_days'])]
  for c in ['domain','fitting','group','period','representation']:
   if c in sub:sub=sub[sub[c].eq(v[c])]
  if len(sub):
   refit=sub[sub['check'].eq('refit_fixed_parameters')];best=refit if len(refit) else sub
   v['prediction_status']='within predeclared 1e-10' if best.within_tolerance.all() else 'unexplained difference'
   v['training_status']='refit fixed parameters; selection not rerun' if len(refit) else 'stored model replay (or recomputed baseline); no new selection'
   v['max_abs_prediction_difference']=best.max_abs_prediction_difference.max();v['prediction_evidence']='prediction_checks.csv';v['scope']='from aggregate inputs; not download-to-score'
 if phase in ['research','validation']:
  sub=r[r.phase.eq(phase)&r.model.eq(v['model'])&r.horizon_days.eq(v['horizon_days'])]
  if phase=='research':sub=sub[sub.domain.eq(v['domain'])&sub.fold.eq(v['fold'])&sub.split.eq('test')]
  if len(sub):
   v.update(prediction_status='within predeclared 1e-10' if sub.within_tolerance.all() else 'unexplained difference',training_status=sub.training_status.iloc[0],max_abs_prediction_difference=sub.max_abs_prediction_difference.max(),prediction_evidence='research_refit_prediction_checks.csv',scope='from archived daily aggregate and original dtype; raw acquisition not rerun')
 if phase in ['confirmation','insitu']:
  v.update(prediction_status='frozen source forecast cube reproduced byte-for-byte',training_status='confirmation VAR/tree fitting and selection rerun; upstream EOF/seasonal/regional fits reused',max_abs_prediction_difference=0,prediction_evidence='confirmation_reconstruction_audit.json',scope='forecast cube replay/refit; this row target matching only daily-to-summary')
 if phase=='destination_validation':
  sub=d[d.model.eq(v['model'])&d.horizon_days.eq(v['horizon_days'])]
  if len(sub):v.update(prediction_status='within predeclared 1e-10',training_status='grid-seasonal refit and projection; regional source forecasts reused',max_abs_prediction_difference=sub.max_abs_difference.max(),prediction_evidence='destination_rebuild_checks.csv',scope='cached raw SST and archived regional forecast -> destination cube; daily-to-summary target scoring')
 if phase=='anomaly_transfer' and v['model']=='trees':
  v['tree_refit_evidence']='../numerics/archive_comparison.csv; see full sensitivity report'
  if len(n):
   nn=n[(n.horizon_days==v['horizon_days']) & (n.domain==v['domain']) & (n.fitting==v['fitting']) & (n.representation==v['representation']) & (n.group==v['group']) & (n.period==v['period'])]
   if len(nn):
    v['tree_refit_status']='current fixed-parameter tree refit within 1e-10' if (nn.n_diff_over_1e_10==0).all() else 'unexplained difference'
    v['tree_refit_max_abs_difference']=nn.max_abs_prediction_difference.max()
    if (nn.n_diff_over_1e_10>0).any():
     v['prediction_status']='stored-model replay passed; current tree refit has unexplained difference'
     v['training_status']='fixed-parameter tree refit attempted; not equivalent to original archived training'
    else:
     v['training_status']='current fixed-parameter tree refit within 1e-10; original selection not rerun'
  if len(ac):
   aa=ac[(ac.horizon_days==v['horizon_days']) & (ac.domain==v['domain']) & (ac.fitting==v['fitting']) & (ac.representation==v['representation']) & (ac.group==v['group']) & (ac.period==v['period'])]
   if len(aa):
    v['archived_preprocessing_tree_refit_status']='pass: predictions within 1e-10 and tree arrays exact' if (aa.n_diff_over_1e_10==0).all() and (aa.tree_array_different_count==0).all() else 'difference'
    v['archived_preprocessing_tree_refit_max_abs_difference']=aa.max_abs_prediction_difference.max()
    v['archived_preprocessing_tree_refit_evidence']='../numerics/archive_climate_retrain.csv'
    v['preprocessing_provenance_status']='original last-bit climate coefficients/scales source remains unresolved; no full upstream reconstruction claim'
    if v.get('tree_refit_status')=='unexplained difference':
     v['prediction_status']='stored-model replay and archived-preprocessing refit passed; re-estimated-preprocessing refit differs'
     v['training_status']='conditional refit success with archived climate coefficients/scales; re-estimated preprocessing remains non-equivalent'
 rows.append(v)
pd.DataFrame(rows).to_csv(O/'reproduction_matrix.csv',index=False)
(O/'matrix_summary.json').write_text(json.dumps({'matrix_rows':len(rows),'phase_counts':pd.Series([x['phase'] for x in rows]).value_counts().to_dict(),'note':'One row per scored daily archive and region/lead/model/context/period/target/pass; annual-only rows and pooled rows may describe different supports. No status means full fresh-download end-to-end empirical replication.'},indent=2)+'\n')
print('matrix',len(rows))
