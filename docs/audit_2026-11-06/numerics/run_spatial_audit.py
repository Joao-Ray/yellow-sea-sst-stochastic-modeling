"""Source EOF tree numerical audit under separately saved protocol."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    assert os.environ.get(k)=='1',k
import json,hashlib,copy,time
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace
import numpy as np
import pandas as pd
import joblib
from src.models.spatial_benchmarks import load_spatial,project_modes,reconstruct,fit_trees,tree_features,shift
from src.models.seasonal import seasonal_design
from src.publication import read_fields
from src.independent import quality_mask
from src.confirmation import verify_inputs
OUT=Path('docs/audit_2026-11-06/numerics')
P=json.loads((OUT/'spatial_protocol.json').read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ah(a):
 a=np.ascontiguousarray(a);return hashlib.sha256(str(a.dtype).encode()+str(a.shape).encode()+a.tobytes()).hexdigest()
def difference(a,b):
 a,b=np.asarray(a),np.asarray(b);good=np.isfinite(a)&np.isfinite(b);v=np.abs(a[good].astype(float)-b[good].astype(float))
 return {'changed':int(np.count_nonzero(v)),'max_abs':float(v.max(initial=0)),'hash_current':ah(a),'hash_variant':ah(b),'missing_mask_changed':bool(np.any(np.isfinite(a)!=np.isfinite(b)))}
def treecmp(a,b):
 counts={'topology':0,'threshold':0,'value':0};first=None
 for i,(aa,bb) in enumerate(zip(a.estimator.estimators_,b.estimator.estimators_)):
  aa,bb=aa.tree_,bb.tree_;shape=aa.node_count!=bb.node_count
  top=shape or any(not np.array_equal(getattr(aa,k),getattr(bb,k)) for k in ['feature','children_left','children_right']);th=shape or not np.array_equal(aa.threshold,bb.threshold);val=shape or not np.array_equal(aa.value,bb.value)
  counts['topology']+=int(top);counts['threshold']+=int(th);counts['value']+=int(val)
  if first is None and (top or th or val):
   n=min(aa.node_count,bb.node_count);ix=np.flatnonzero((aa.feature[:n]!=bb.feature[:n])|(aa.threshold[:n]!=bb.threshold[:n])|(aa.children_left[:n]!=bb.children_left[:n])|(aa.children_right[:n]!=bb.children_right[:n]));j=int(ix[0]) if len(ix) else 0
   first={'tree':i,'node':j,'nodes_current':aa.node_count,'nodes_variant':bb.node_count,'feature_current':int(aa.feature[j]),'feature_variant':int(bb.feature[j]),'threshold_current_hex':float(aa.threshold[j]).hex(),'threshold_variant_hex':float(bb.threshold[j]).hex()}
 return dict(counts,first=first)
starttime=time.time();frozen=verify_inputs();protected={p:digest(p) for p in frozen['input_sha256']};cfg=frozen['config']
oldcube=np.load('data/processed/confirmation/locked_forecasts.npz')
oldmodels=joblib.load('data/processed/confirmation/tree_models.joblib')
fieldcfg=json.loads(Path('configs/publication.json').read_text());basefrozen=json.loads(Path('paper/validation/frozen_protocol.json').read_text())
dates,values,weights,fixed,lat,lon,distance,rawrecords=read_fields(fieldcfg,basefrozen)
values=values.astype(float);spatial=load_spatial('paper/submission/results/spatial_parameters.json');basecycle,baseanomaly,basescores=project_modes(values,dates,spatial)
keep=dates>=pd.Timestamp(cfg['external_start']);edates=dates[keep];assert np.array_equal(oldcube['dates'],edates.strftime('%Y-%m-%d'))
nt,nc=values[keep].shape
obs={'full_grid_OISST':values[keep]};wts={'full_grid_OISST':np.tile(weights,(nt,1))};externalrecords=[]
for pas in ['ascending','descending']:
 obs['AMSR2_'+pas]=np.full((nt,nc),np.nan);wts['AMSR2_'+pas]=np.zeros((nt,nc))
pos={str(d.date()):i for i,d in enumerate(edates)}
for path in sorted(Path('data/raw/confirmation').glob('amsr2-*.npz'))+sorted(Path('data/raw/independent').glob('amsr2-*.npz')):
 stamp=path.stem.removeprefix('amsr2-')
 if stamp not in pos:continue
 meta=json.loads(path.with_suffix('.json').read_text());assert digest(path)==meta['subset_sha256'];externalrecords.append({'file':str(path),'sha256':meta['subset_sha256']})
 with np.load(path) as s:
  yy,xx=np.meshgrid(s['lat'],s['lon'],indexing='ij');assert np.array_equal(yy[fixed],lat) and np.array_equal(xx[fixed],lon)
  for pi,pas in enumerate(['ascending','descending']):
   valid=quality_mask(s['SST'][pi],s['time'][pi],[s[k][pi] for k in ['land_mask','coast_mask','sea_ice_mask','noobs_mask']],fixed)[fixed]
   if valid.sum()<cfg['minimum_external_cells']:continue
   i=pos[stamp];wts['AMSR2_'+pas][i,valid]=weights[valid]/weights[valid].sum();obs['AMSR2_'+pas][i,valid]=s['SST'][pi][fixed][valid]
(OUT/'spatial_input_chain.json').write_text(json.dumps({'source_hashes':{p:digest(p) for p in ['src/models/spatial_benchmarks.py','src/models/spatial.py','src/models/seasonal.py','src/publication.py',str(OUT/'run_spatial_audit.py')]},'protocol_sha256':digest(OUT/'spatial_protocol.json'),'fixed_raw_inputs':rawrecords,'external_caches':externalrecords,'values_hash':ah(values),'dates_hash':ah(dates.to_numpy()),'coefficient_hash':ah(spatial.coefficients),'eof_basis_hash':ah(spatial.basis),'weights_hash':ah(weights),'first_cell_latitude':float(lat[0]),'first_cell_longitude':float(lon[0]),'selected_hyperparameters':{str(h):m.to_dict() for h,m in oldmodels.items()},'numpy_configuration':'See numpy_config.txt; inherited versions and thread settings in environment.json'},indent=2)+'\n')
with open(OUT/'numpy_config.txt','w') as fp:
 import contextlib
 with contextlib.redirect_stdout(fp):np.show_config()
basepred={};basemodel={};results=[];daily=[];extremes=[];seasons=[];traces=[];paramhex={};archivecomp=[];allgriddelta={};originals={};intervals=[];blockcache={}
oldmetric=pd.read_csv('data/processed/confirmation/metrics.csv');rankrows=[]
for variant in P['variants']:
 s=copy.deepcopy(spatial)
 if variant.startswith('single_intercept'):
  s.coefficients[0,0]=np.nextafter(s.coefficients[0,0],np.inf if variant.endswith('positive') else -np.inf)
 elif variant.startswith('all_intercepts'):
  s.coefficients[0,:]=np.nextafter(s.coefficients[0,:],np.inf if variant.endswith('positive') else -np.inf)
 if variant=='equivalent_seasonal_sum':
  mat=seasonal_design(dates,s.origin,s.harmonics,s.trend)
  cycle=np.zeros((len(dates),len(weights)))
  for j in range(mat.shape[1]):cycle+=mat[:,j,None]*s.coefficients[j,None,:]
  anomaly=values-cycle;scores=anomaly@(np.sqrt(s.weights)[:,None]*s.basis)
 else:cycle,anomaly,scores=project_modes(values,dates,s)
 paramhex[variant]=[{'cell':int(j),'lat':float(lat[j]),'lon':float(lon[j]),'before_hex':float(spatial.coefficients[0,j]).hex(),'after_hex':float(s.coefficients[0,j]).hex()} for j in np.flatnonzero(s.coefficients[0]!=spatial.coefficients[0])]
 for h in P['horizons']:
  om=oldmodels[h];hp=om.estimator.get_params();m=fit_trees(scores,dates,cfg['train_end'],h,om.lags,hp['min_samples_leaf'],hp['max_features'],hp['n_estimators'],hp['random_state'])
  pred64=reconstruct(cycle,anomaly,scores,m.predict(scores,dates),s,h)[keep];pred=pred64.astype('float32');x=tree_features(scores,dates,h,om.lags);bx=tree_features(basescores,dates,h,om.lags)
  if variant=='current_refit':basepred[h]=pred64;basemodel[h]=m;originals['h'+str(h)]=pred
  ref64=basepred[h];ref=ref64.astype('float32');d64=pred64-ref64;diff=pred.astype(float)-ref.astype(float);allgriddelta[f'h{h}__{variant}']=diff.astype('float32')
  tr={'variant':variant,'horizon_days':h,'cycle':difference(basecycle,cycle),'modal_scores':difference(basescores,scores),'features_float64':difference(bx,x),'features_float32':difference(bx.astype('float32'),x.astype('float32')),'target_increments':difference(basescores-shift(basescores,h),scores-shift(scores,h)),'trees_vs_current':treecmp(basemodel[h],m),'prediction_float64':difference(ref64,pred64),'prediction_float32':difference(ref,pred),'tree_hashes':[{k:ah(getattr(t.tree_,k)) for k in ['children_left','children_right','feature','threshold','value']} for t in m.estimator.estimators_]}
  if variant=='current_refit':tr['trees_vs_archive']=treecmp(om,m);tr['forecast_vs_archive']=difference(oldcube[f'h{h}__eof_extra_trees'],pred)
  traces.append(tr)
  for target in obs:
   y=obs[target];w=wts[target];present=w.sum(1)>0;be=oldcube[f'h{h}__grid_anomaly_persistence'].astype(float)-y;err=pred.astype(float)-y;referr=ref.astype(float)-y
   losses=np.nansum(err**2*w,axis=1);loss0=np.nansum(referr**2*w,axis=1);bloss=np.nansum(be**2*w,axis=1);mae=np.nansum(np.abs(err)*w,axis=1);bias=np.nansum(err*w,axis=1)
   for period,pm in [('2023-2025',edates.year<2026),('2026-Jan-Aug',edates.year==2026)]:
    valid=pm&present;ids=np.flatnonzero(valid);pv=edates[ids];ncell=np.count_nonzero(w[valid],axis=1);count=int(ncell.sum());selected=(pm[:,None])&(w>0);ad=np.abs(diff[selected]);ms=float(losses[valid].mean());ms0=float(loss0[valid].mean());mb=float(bloss[valid].mean());r=np.sqrt(ms);r0=np.sqrt(ms0);br=np.sqrt(mb)
    meta={'variant':variant,'horizon_days':h,'target':target,'period':period}
    row=dict(meta,n_days=len(ids),n_cell_days=count,rmse=r,current_rmse=r0,delta_rmse=r-r0,baseline_rmse=br,skill=1-r/br,current_skill=1-r0/br,skill_sign_changed=bool((r<br)!=(r0<br)),mae=float(mae[valid].mean()),bias=float(bias[valid].mean()),max_abs_float64_prediction_difference=float(np.max(abs(d64[selected]))),max_abs_float32_prediction_difference=float(ad.max()),n_nonzero_cell_differences=int(np.count_nonzero(ad)),n_cell_differences_gt_1e_6=int(np.sum(ad>1e-6)))
    for quant in [0,.5,.9,.95,.99,1]:row[f'abs_delta_q{quant:g}']=float(np.quantile(ad,quant))
    results.append(row)
    for ix in ids:daily.append(dict(meta,date=str(edates[ix].date()),n_cells=int(np.count_nonzero(w[ix])),mse=float(losses[ix]),current_mse=float(loss0[ix]),baseline_mse=float(bloss[ix]),mae=float(mae[ix]),bias=float(bias[ix]),max_abs_prediction_difference=float(np.max(abs(diff[ix,w[ix]>0])))))
    ij=np.argwhere(selected);largest=np.argsort(-ad,kind='stable')[:5]
    for j in largest:
     ti,ci=ij[j];extremes.append(dict(meta,date=str(edates[ti].date()),lat=float(lat[ci]),lon=float(lon[ci]),absolute_delta=float(ad[j]),signed_delta=float(diff[ti,ci]),current_prediction=float(ref[ti,ci]),variant_prediction=float(pred[ti,ci])))
    for season,months in [('DJF',[12,1,2]),('MAM',[3,4,5]),('JJA',[6,7,8]),('SON',[9,10,11])]:
     ss=selected&np.isin(edates.month,months)[:,None];aa=np.abs(diff[ss])
     if len(aa):seasons.append(dict(meta,season=season,n_cell_days=len(aa),median=float(np.median(aa)),p95=float(np.quantile(aa,.95)),maximum=float(aa.max()),n_nonzero=int(np.count_nonzero(aa))))
    targ='full_grid_OISST' if target=='full_grid_OISST' else 'matched_grid_AMSR2';pas='all' if target=='full_grid_OISST' else target.split('_')[1]
    old=oldmetric.loc[oldmetric.period.eq(period)&oldmetric.target.eq(targ)&oldmetric['pass'].eq(pas)&oldmetric.horizon_days.eq(h)]
    vals=dict(zip(old.model,old.rmse));oldscore=vals['eof_extra_trees'];vals['eof_extra_trees']=r;rank=sorted(vals,key=lambda k:(vals[k],k)).index('eof_extra_trees')+1
    rankrows.append(dict(meta,model='eof_extra_trees',rank=rank,rmse=r,original_archived_rmse=oldscore))
    if variant=='current_refit':archivecomp.append(dict(meta,rmse_current=r,rmse_archive=oldscore,absolute_rmse_difference=abs(r-oldscore),max_abs_grid_prediction_difference=float(np.max(abs(pred.astype(float)[selected]-oldcube[f'h{h}__eof_extra_trees'].astype(float)[selected])))))
    if variant!='current_refit':
     calendar=np.flatnonzero(pm);v=np.column_stack([loss0[calendar],losses[calendar],bloss[calendar]]);v[~present[calendar]]=np.nan
     for block in P['uncertainty']['circular_calendar_block_days']:
      ck=(len(calendar),block)
      if ck not in blockcache:
       rng=np.random.default_rng(P['uncertainty']['seed']);starts=rng.integers(0,len(calendar),size=(P['uncertainty']['replicates'],int(np.ceil(len(calendar)/block))));blockcache[ck]=((starts[:,:,None]+np.arange(block))%len(calendar)).reshape(P['uncertainty']['replicates'],-1)[:,:len(calendar)]
      sm=np.nanmean(v[blockcache[ck]],axis=1);rr=np.sqrt(sm);sk0=1-rr[:,0]/rr[:,2];sk1=1-rr[:,1]/rr[:,2];u=dict(meta,block_days=block,replicates=len(sm))
      for name,a in [('delta_rmse',rr[:,1]-rr[:,0]),('current_skill',sk0),('variant_skill',sk1),('delta_skill',sk1-sk0)]:
       lo,hi=np.quantile(a,[.025,.975]);u[name+'_lower']=float(lo);u[name+'_upper']=float(hi)
      intervals.append(u)
  print('completed',variant,'h',h,'elapsed',round(time.time()-starttime,1),flush=True)
  pd.DataFrame(results).to_csv(OUT/'spatial_scores.csv',index=False);pd.DataFrame(archivecomp).to_csv(OUT/'spatial_archive_comparison.csv',index=False)
# Preserve complete grid perturbation, coordinates and forecasts (locally derived, not raw retrievals).
np.savez_compressed(OUT/'spatial_prediction_deltas.npz',dates=edates.strftime('%Y-%m-%d').to_numpy(dtype='U10'),lat=lat,lon=lon,**allgriddelta)
np.savez_compressed(OUT/'spatial_current_forecasts.npz',dates=edates.strftime('%Y-%m-%d').to_numpy(dtype='U10'),lat=lat,lon=lon,**originals)
pd.DataFrame(daily).to_csv(OUT/'spatial_daily_losses.csv.gz',index=False,compression={'method':'gzip','mtime':0})
pd.DataFrame(intervals).to_csv(OUT/'spatial_paired_intervals.csv',index=False)
pd.DataFrame(extremes).to_csv(OUT/'spatial_extreme_dates.csv',index=False)
pd.DataFrame(seasons).to_csv(OUT/'spatial_seasonal_differences.csv',index=False)
ranks=pd.DataFrame(rankrows);r0=ranks[ranks.variant.eq('current_refit')].drop(columns=['variant','rmse','original_archived_rmse']).rename(columns={'rank':'current_rank'});ranks=ranks.merge(r0,on=['horizon_days','target','period','model']);ranks['rank_changed']=ranks['rank']!=ranks.current_rank;ranks.to_csv(OUT/'spatial_rankings.csv',index=False)
(OUT/'spatial_trace.json').write_text(json.dumps(traces,indent=2)+'\n');(OUT/'spatial_exact_perturbations.json').write_text(json.dumps(paramhex,indent=2)+'\n')
assert all(digest(p)==v for p,v in protected.items())
scores=pd.DataFrame(results);summary={'completed_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.time()-starttime,'fits':len(traces),'scores':len(scores),'original_archives_unchanged':True,'max_abs_grid_prediction_difference':float(scores.max_abs_float32_prediction_difference.max()),'max_abs_precast_prediction_difference':float(scores.max_abs_float64_prediction_difference.max()),'max_abs_rmse_difference':float(scores.delta_rmse.abs().max()),'max_current_vs_archive_grid_difference':float(pd.DataFrame(archivecomp).max_abs_grid_prediction_difference.max()),'ranking_changes':int(ranks.rank_changed.sum()),'baseline_skill_sign_changes':int(scores.skill_sign_changed.sum()),'by_variant':scores.groupby('variant').agg(max_grid_delta=('max_abs_float32_prediction_difference','max'),max_rmse_delta=('delta_rmse',lambda v:float(v.abs().max()))).reset_index().to_dict('records'),'scope':P['scope'],'limitation':'Locked seasonal field/EOF basis retained; no refit of eigenvectors, no numerical sensitivity study of buoy matching, no original historical 18-group reconstruction, no original roundoff root cause identified.'}
(OUT/'spatial_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
