"""Independently recompute reported score summaries from complete saved pairs/losses."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
P=Path('docs/audit_2026-11-06/numerics')
keys=['period','domain','fitting','representation','family','group','horizon_days','variant']
s=pd.read_csv(P/'scores.csv',float_precision='round_trip');pairs=pd.read_csv(P/'paired_predictions.csv.gz',parse_dates=['date'],float_precision='round_trip')
assert len(s)==360
assert len(json.loads((P/'trace.json').read_text()))==180
assert not pairs.duplicated(keys+['date']).any()
calc=[]
for key,q in pairs.groupby(keys):
 assert q.date.is_monotonic_increasing
 error=q.prediction_variant-q.observed
 calc.append(dict(zip(keys,key),rmse=np.sqrt(np.mean(error**2)),max_difference=np.max(np.abs(q.prediction_variant-q.prediction_current))))
c=pd.DataFrame(calc).merge(s,on=keys,suffixes=('_recomputed','_saved'),validate='one_to_one')
rerr=float(np.max(np.abs(c.rmse_recomputed-c.rmse_saved)));assert rerr<1e-12
assert np.allclose(c.max_difference,c.abs_delta_q1,rtol=0,atol=1e-12)
sp=pd.read_csv(P/'spatial_scores.csv',float_precision='round_trip');dl=pd.read_csv(P/'spatial_daily_losses.csv.gz',float_precision='round_trip')
sk=['variant','horizon_days','target','period'];assert len(sp)==126 and len(json.loads((P/'spatial_trace.json').read_text()))==21
assert not dl.duplicated(sk+['date']).any()
re=dl.groupby(sk).mse.mean().pow(.5).rename('recomputed_rmse').reset_index().merge(sp,on=sk,validate='one_to_one');serr=float(np.max(abs(re.recomputed_rmse-re.rmse)));assert serr<1e-12
rep=json.loads((P/'preprocessing_repeats.json').read_text());assert rep['all_equal']
tr=json.loads((P/'spatial_training_target_trace.json').read_text());assert all(r['float32_training_features_identical'] for r in tr['rows'])
regtr=json.loads((P/'trace.json').read_text());repeat=[r for r in regtr if r['variant']=='same_environment_repeat'];assert len(repeat)==36 and all(r['trees_vs_current'][k]==0 for r in repeat for k in ['topology_changed_trees','threshold_changed_trees','value_changed_trees'])
assert len(pd.read_csv(P/'paired_block_intervals.csv'))==576
assert len(pd.read_csv(P/'spatial_paired_intervals.csv'))==216
# Stored grid differences reproduce each scored full-grid RMSE difference from the locked observation cube.
with np.load(P/'spatial_prediction_deltas.npz') as delta,np.load(P/'spatial_current_forecasts.npz') as cur,np.load('data/processed/confirmation/locked_forecasts.npz') as archive:
 days=pd.DatetimeIndex(delta['dates']);w=archive['weights'];worst=0
 for row in sp.loc[sp.target.eq('full_grid_OISST')].itertuples():
  h=row.horizon_days;pi=cur['h'+str(h)].astype(float)+delta[f'h{h}__{row.variant}'].astype(float);observed=archive['analysis'].astype(float);sel=days.year<2026 if row.period=='2023-2025' else days.year==2026
  rmse=np.sqrt(np.mean(((pi[sel]-observed[sel])**2)@w));worst=max(worst,float(abs(rmse-row.rmse)))
 assert worst<1e-10
targeted=pd.read_csv(P/'archive_climate_retrain.csv',float_precision='round_trip')
assert len(targeted)==9 and (targeted.n_diff_over_1e_10==0).all() and (targeted.tree_array_different_count==0).all()
checks={'archived_preprocessing_refit_comparisons':len(targeted),'archived_preprocessing_refit_max_delta':float(targeted.max_abs_prediction_difference.max()),'regional_score_rows_verified':len(c),'regional_prediction_rows':len(pairs),'regional_max_recomputed_rmse_difference':rerr,'regional_same_environment_refits_equal_tree_arrays':len(repeat),'spatial_score_rows_verified':len(re),'spatial_daily_loss_rows':len(dl),'spatial_max_recomputed_rmse_difference':serr,'spatial_grid_delta_reconstruction_max_rmse_difference':worst,'paired_intervals':792,'preprocessing_repeats_identical':True,'spatial_float32_training_inputs_identical_all_variants':True,'historical_18_group_artifacts_verified':False,'scientific_interpretation':'Internal consistency verification; not independent acquisition and not proof of global stability.'}
(P/'verification.json').write_text(json.dumps(checks,indent=2)+'\n');print(json.dumps(checks,indent=2))
