"""Bounded audit of regional ExtraTrees numerical sensitivity; never edits archives."""
import os
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    if os.environ.get(name) != '1':
        raise RuntimeError('Set '+name+'=1 before Python starts')
import sys, json, hashlib, platform, subprocess, time, copy
from pathlib import Path
from dataclasses import replace
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import scipy, sklearn, joblib
from threadpoolctl import threadpool_info
from src.anomaly_transfer import inputs, config
from src.models.anomaly_transfer import fit_climate, design, decode
from src.models.process_transfer import fit_increment
from src.models.seasonal import seasonal_design

OUT=Path('docs/audit_2026-11-06/numerics')
PROTO=json.loads((OUT/'protocol.json').read_text())
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ah(a):
    a=np.ascontiguousarray(a)
    return hashlib.sha256(str(a.dtype).encode()+str(a.shape).encode()+a.tobytes()).hexdigest()
def delta(a,b):
    a,b=np.asarray(a),np.asarray(b)
    if a.shape!=b.shape:return {'shape_changed':True,'shape_a':a.shape,'shape_b':b.shape}
    valid=np.isfinite(a)&np.isfinite(b)
    z=np.abs(a[valid].astype(float)-b[valid].astype(float))
    return {'shape_changed':False,'n_changed':int(np.count_nonzero(z)),'max_abs':float(z.max(initial=0)),
            'missing_mask_changed':bool(np.any(np.isfinite(a)!=np.isfinite(b))), 'hash_a':ah(a),'hash_b':ah(b)}
class SumCycle:
    def __init__(self,original):self.original=original
    def predict(self,index):
        o=self.original
        values=np.sum(seasonal_design(index,o.origin,o.harmonics,o.trend)*np.asarray(o.coefficients)[None,:],axis=1)
        return pd.Series(values,index=index,name='deterministic_sst_celsius')
def variant_climate(c,name):
    if name in ('current_refit','same_environment_repeat'):return c
    if name=='equivalent_seasonal_sum':
        return replace(c,sst_cycle=SumCycle(c.sst_cycle),driver_cycles={k:SumCycle(v) for k,v in c.driver_cycles.items()})
    coeff=list(c.sst_cycle.coefficients)
    coeff[0]=float(np.nextafter(coeff[0],np.inf if name.endswith('positive') else -np.inf))
    return replace(c,sst_cycle=replace(c.sst_cycle,coefficients=tuple(coeff)))
def tree_compare(a,b):
    structural=threshold=value=0; first=None
    for i,(ta,tb) in enumerate(zip(a.fitted.estimators_,b.fitted.estimators_)):
        aa,bb=ta.tree_,tb.tree_
        shape=aa.node_count!=bb.node_count
        top=shape or any(not np.array_equal(getattr(aa,k),getattr(bb,k)) for k in ['feature','children_left','children_right'])
        th=shape or not np.array_equal(aa.threshold,bb.threshold)
        va=shape or not np.array_equal(aa.value,bb.value)
        structural+=top;threshold+=th;value+=va
        if first is None and (top or th or va):
            fields={}
            n=min(aa.node_count,bb.node_count)
            inds=np.flatnonzero((aa.feature[:n]!=bb.feature[:n])|(aa.threshold[:n]!=bb.threshold[:n])|(aa.children_left[:n]!=bb.children_left[:n])|(aa.children_right[:n]!=bb.children_right[:n]))
            j=int(inds[0]) if len(inds) else 0
            for k in ['feature','children_left','children_right','threshold','n_node_samples','impurity','value']:
                fields[k]={'current':np.asarray(getattr(aa,k)[j]).tolist(),'other':np.asarray(getattr(bb,k)[j]).tolist()}
            first={'tree_index':i,'node_index':j,'nodes_current':aa.node_count,'nodes_other':bb.node_count,'node':fields}
    return {'topology_changed_trees':int(structural),'threshold_changed_trees':int(threshold),'value_changed_trees':int(value),'first_tree_difference':first}
def tree_hash(m):
    return [{k:ah(getattr(t.tree_,k)) for k in ['feature','children_left','children_right','threshold','value']} for t in m.fitted.estimators_]
def zvalues(m,x):return (x.to_numpy(float)-m.mean)/m.scale

started=time.time()
source_paths=['configs/anomaly_transfer.json','src/models/seasonal.py','src/models/process_transfer.py','src/models/anomaly_transfer.py','src/anomaly_transfer.py',str(OUT/'run_audit.py')]
protected_paths=[Path('data/processed/anomaly_transfer')/n for n in ['models.joblib','predictions.csv','climatology_parameters.json','parameters.json','selection.csv','metrics.csv']]
protected={str(p):digest(p) for p in protected_paths}
(OUT/'environment.json').write_text(json.dumps({'recorded_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'joblib':joblib.__version__,'threadpools':threadpool_info(),'environment':{n:os.environ[n] for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']},'tree_n_jobs':2,'random_seed':20261016,'fit_order':'representation,group,horizon,variant,domain in protocol list order; all target dates ascending; feature columns as code emits','float_type':'float64 preprocessing/scaling/targets; scikit-learn ExtraTrees validates X to float32; threshold/value storage float64','source_hashes':{p:digest(p) for p in source_paths},'protocol_sha256':digest(OUT/'protocol.json'),'protected_archives':protected,'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()},indent=2)+'\n')
from importlib.metadata import distributions
(OUT/'installed_packages.txt').write_text('\n'.join(sorted(d.metadata['Name']+'=='+d.version for d in distributions()))+'\n')
sst,weather,indig=inputs();cfg=config();archive=joblib.load('data/processed/anomaly_transfer/models.joblib')
oldpred=pd.read_csv('data/processed/anomaly_transfer/predictions.csv',parse_dates=['date'],float_precision='round_trip')
oldmetrics=pd.read_csv('data/processed/anomaly_transfer/metrics.csv',float_precision='round_trip')
climates={d:fit_climate(sst[d],weather[d],cfg['train_end'],cfg['normalization_harmonics'],cfg['normalization_trend']) for d in sst}
climrecords={}
for d,c in climates.items():
    ac=archive['climates'][d]
    climrecords[d]={'current':c.to_dict(),'archived':ac.to_dict(),'coefficient_diff':delta(c.sst_cycle.coefficients,ac.sst_cycle.coefficients),'decoded_cycle_diff':delta(c.sst_cycle.predict(sst.index),ac.sst_cycle.predict(sst.index)),'sst_scale_current':c.sst_scale,'sst_scale_archived':ac.sst_scale,'exact_intercept_by_variant':{v:{'repr':repr(variant_climate(c,v).sst_cycle.coefficients[0]),'hex':float(variant_climate(c,v).sst_cycle.coefficients[0]).hex()} for v in ['current_refit','sst_intercept_nextafter_positive','sst_intercept_nextafter_negative']}}
roundtrip=pd.read_csv('data/processed/process_transfer/regional_sst.csv',index_col='date',parse_dates=True,float_precision='round_trip')
default=pd.read_csv('data/processed/process_transfer/regional_sst.csv',index_col='date',parse_dates=True)
(OUT/'input_chain.json').write_text(json.dumps({'aggregated_input_hashes':indig,'csv_parser_control':delta(roundtrip.to_numpy(),default.to_numpy()),'raw_sst_provenance':json.loads(Path('data/processed/process_transfer/sst_provenance.json').read_text()),'climates':climrecords},indent=2)+'\n')
rows=[]; traces=[]; comp=[]; points=[]; seasonal=[]; extreme=[]; uncertainty=[]; hashes={}; blockcache={}

def paired_boot(y,base,reference,variant,block,n):
    key=(len(y),block,n)
    if key not in blockcache:
        rng=np.random.default_rng(PROTO['uncertainty']['seed'])
        starts=rng.integers(0,len(y),size=(n,int(np.ceil(len(y)/block))))
        blockcache[key]=((starts[:,:,None]+np.arange(block))%len(y)).reshape(n,-1)[:,:len(y)]
    idx=blockcache[key]
    mse=np.column_stack([(reference-y)**2,(variant-y)**2,(base-y)**2])
    means=mse[idx].mean(axis=1)
    rm=np.sqrt(means)
    rdelta=rm[:,1]-rm[:,0]; sk0=1-rm[:,0]/rm[:,2];sk1=1-rm[:,1]/rm[:,2]
    out={}
    for k,a in [('delta_rmse',rdelta),('delta_skill',sk1-sk0),('current_skill',sk0),('variant_skill',sk1)]:
        lo,hi=np.quantile(a,[.025,.975]);out[k+'_lower']=float(lo);out[k+'_upper']=float(hi)
    return out

for rep in PROTO['representations']:
 for group in PROTO['groups']:
  end=cfg['date_end'] if group=='sst' else cfg['forcing_end']
  ss={d:sst[d].loc[:end] for d in sst};ww={d:weather[d].reindex(ss[d].index) for d in sst}
  for h in PROTO['horizons']:
   key=f'{rep}__trees__{group}__h{h}'
   current_models={}; current_design={}; current_predictions={}
   for variant in PROTO['variants']:
    vc={d:variant_climate(climates[d],variant) for d in sst}
    designs={d:design(ss[d],ww[d],vc[d],rep,h,group) for d in sst}
    fits={}
    for d,(x,o,state) in designs.items():
     archived=archive['models'][key+'__'+d]
     m=fit_increment(x,o,state,'trees',archived.hyperparameter,cfg['train_end'],cfg['random_seed'],cfg['tree_estimators']);fits[d]=m
     if variant=='current_refit':current_models[d]=m;current_design[d]=(x,o,state)
     mx,mo,ms=current_design[d];mm=current_models[d]
     mask=(state.index<=cfg['train_end'])&np.isfinite(x.to_numpy()).all(1)&np.isfinite(o)&np.isfinite(state)
     mz=zvalues(mm,mx);z=zvalues(m,x)
     current_target=(ms-mo).to_numpy();target=(state-o).to_numpy()
     tr={'model':key,'domain_fit':d,'variant':variant,'hyperparameter':m.hyperparameter,'training_rows':m.training_rows,'sst_unchanged_sha256':ah(ss[d].to_numpy()),'seasonal_state':delta(ms.to_numpy(),state.to_numpy()),'features_float64':delta(mx.to_numpy(),x.to_numpy()),'scaled_features_float64':delta(mz,z),'scaled_features_float32':delta(mz.astype('float32'),z.astype('float32')),'training_target_increments':delta(current_target[mask],target[mask]),'trees_vs_current':tree_compare(mm,m)}
     if variant=='current_refit':tr['trees_vs_archive']=tree_compare(archived,m);tr['scaler_vs_archive']={'mean':delta(archived.mean,m.mean),'scale':delta(archived.scale,m.scale)}
     difference=np.abs(z-mz);finite=np.isfinite(difference);changed=np.argwhere(finite&(difference!=0))
     tr['first_scaled_feature_differences']=[{'target_date':str(x.index[i].date()),'feature':x.columns[j],'current_hex':float(mz[i,j]).hex(),'variant_hex':float(z[i,j]).hex(),'current_float32':float(np.float32(mz[i,j])),'variant_float32':float(np.float32(z[i,j]))} for i,j in changed[:8]]
     traces.append(tr);hashes[key+'__'+d+'__'+variant]=tree_hash(m)
    for d,mode,md in [('yellow_bohai','source_local','yellow_bohai'),('northern_ecs','destination_local','northern_ecs'),('northern_ecs','source_transfer','yellow_bohai')]:
     x,o,state=designs[d];prediction=decode(fits[md].predict(x,o),vc[d],rep)
     ck=(d,mode)
     if variant=='current_refit':current_predictions[ck]=prediction
     reference=current_predictions[ck]
     # Baseline is fixed to unperturbed current climate. Do not move reference goalposts.
     cycle=climates[d].sst_cycle.predict(ss[d].index)
     baseline=ss[d].shift(h)+cycle-cycle.shift(h)
     for period,(start,stop) in cfg['test_periods'].items():
      if stop>end:continue
      dates=ss[d].loc[start:stop].index
      y=ss[d].loc[dates].to_numpy();p=prediction.loc[dates].to_numpy();r=reference.loc[dates].to_numpy();b=baseline.loc[dates].to_numpy()
      assert np.isfinite(np.column_stack([y,p,r,b])).all()
      err=p-y;err0=r-y;diff=p-r;ad=np.abs(diff);rmse=float(np.sqrt(np.mean(err**2)));rmse0=float(np.sqrt(np.mean(err0**2)));br=float(np.sqrt(np.mean((b-y)**2)))
      meta={'period':period,'domain':d,'fitting':mode,'representation':rep,'family':'trees','group':group,'horizon_days':h,'variant':variant}
      row=dict(meta,n_days=len(y),rmse=rmse,current_rmse=rmse0,delta_rmse=rmse-rmse0,mae=float(np.mean(abs(err))),bias=float(np.mean(err)),baseline_rmse=br,skill=1-rmse/br,current_skill=1-rmse0/br,skill_sign_changed=bool((rmse<br)!=(rmse0<br)),n_different_predictions=int(np.count_nonzero(diff)),n_diff_over_1e_10=int(np.sum(ad>1e-10)),max_difference_date=str(dates[int(np.argmax(ad))].date()))
      for quant in [0,.5,.9,.95,.99,1]:row[f'abs_delta_q{quant:g}']=float(np.quantile(ad,quant))
      rows.append(row)
      old=oldpred.loc[(oldpred.period==period)&(oldpred.domain==d)&(oldpred.fitting==mode)&(oldpred.representation==rep)&(oldpred.family=='trees')&(oldpred.group==group)&(oldpred.horizon_days==h)].set_index('date').reindex(dates)
      if variant=='current_refit':
       a=old.predicted.to_numpy();comp.append(dict(meta,n_days=len(y),max_abs_prediction_difference=float(np.max(abs(p-a))),rmse_current=rmse,rmse_archive=float(np.sqrt(np.mean((a-y)**2))),n_diff_over_1e_10=int(np.sum(abs(p-a)>1e-10)),finite_equal_dates=bool(np.isfinite(a).all())))
      # Complete paired predictions, including zero differences; compressed after all rows.
      pp=pd.DataFrame({'date':dates,'observed':y,'prediction_current':r,'prediction_variant':p,'baseline_prediction':b,'delta':diff})
      for k,v in meta.items():pp[k]=v
      points.append(pp)
      seas=pd.Series(dates.month).map({12:'DJF',1:'DJF',2:'DJF',3:'MAM',4:'MAM',5:'MAM',6:'JJA',7:'JJA',8:'JJA',9:'SON',10:'SON',11:'SON'}).to_numpy()
      for season in ['DJF','MAM','JJA','SON']:
       z=ad[seas==season]
       if len(z):seasonal.append(dict(meta,season=season,n_days=len(z),median_abs_delta=float(np.median(z)),p95_abs_delta=float(np.quantile(z,.95)),max_abs_delta=float(z.max()),n_diff_over_1e_10=int(np.sum(z>1e-10))))
      for i in np.argsort(-ad,kind='stable')[:5]:extreme.append(dict(meta,date=str(dates[i].date()),delta=float(diff[i]),absolute_delta=float(ad[i]),observed=float(y[i]),current_prediction=float(r[i]),variant_prediction=float(p[i])))
      if variant!='current_refit':
       for block in PROTO['uncertainty']['circular_calendar_block_days']:
        u=paired_boot(y,b,r,p,block,PROTO['uncertainty']['replicates']);uncertainty.append(dict(meta,block_days=block,replicates=PROTO['uncertainty']['replicates'],**u))
    print('completed',key,variant,'elapsed_s',round(time.time()-started,1),flush=True)
    pd.DataFrame(rows).to_csv(OUT/'scores.csv',index=False)
    pd.DataFrame(comp).to_csv(OUT/'archive_comparison.csv',index=False)
    (OUT/'trace.json').write_text(json.dumps(traces,indent=2)+'\n')

scores=pd.DataFrame(rows)
# Rank all tree groups together with fixed archived ridge comparators in the same context.
rankkeys=['period','domain','fitting','representation','horizon_days']
rankrows=[]
for keys,q in scores.groupby(rankkeys):
 mask=np.ones(len(oldmetrics),bool)
 for k,v in zip(rankkeys,keys):mask&=oldmetrics[k].eq(v)
 ridge=oldmetrics.loc[mask&oldmetrics.family.eq('ridge')]
 for variant,qq in q.groupby('variant'):
  candidates={f'trees__{r.group}':r.rmse for r in qq.itertuples()}
  candidates.update({f'ridge__{r.group}':r.rmse for r in ridge.itertuples()})
  ordering=sorted(candidates,key=lambda k:(candidates[k],k))
  for label,val in candidates.items():rankrows.append(dict(zip(rankkeys,keys),variant=variant,model=label,rmse=val,rank=ordering.index(label)+1))
ranks=pd.DataFrame(rankrows)
base=ranks[ranks.variant.eq('current_refit')].drop(columns=['variant','rmse']).rename(columns={'rank':'current_rank'})
ranks=ranks.merge(base,on=rankkeys+['model']);ranks['rank_changed']=ranks['rank']!=ranks['current_rank']
ranks.to_csv(OUT/'rankings.csv',index=False)
pd.DataFrame(uncertainty).to_csv(OUT/'paired_block_intervals.csv',index=False)
pd.DataFrame(seasonal).to_csv(OUT/'seasonal_differences.csv',index=False)
pd.DataFrame(extreme).to_csv(OUT/'extreme_dates.csv',index=False)
pd.concat(points,ignore_index=True).to_csv(OUT/'paired_predictions.csv.gz',index=False,compression={'method':'gzip','mtime':0})
(OUT/'tree_array_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
assert all(digest(p)==v for p,v in protected.items())
summary={'completed_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.time()-started,'protocol_sha256':digest(OUT/'protocol.json'),'n_fits':len(traces),'n_scores':len(scores),'n_archive_comparisons':len(comp),'n_paired_intervals':len(uncertainty),'all_original_archives_unchanged':True,'max_abs_daily_prediction_delta':float(scores['abs_delta_q1'].max()),'max_abs_rmse_delta':float(scores.delta_rmse.abs().max()),'ranking_changes':int(ranks.rank_changed.sum()),'baseline_skill_sign_changes':int(scores.skill_sign_changed.sum()),'by_variant':scores.groupby('variant').agg(max_abs_daily_difference=('abs_delta_q1','max'),max_abs_rmse_difference=('delta_rmse',lambda x:float(x.abs().max())),n_scores=('rmse','size')).reset_index().to_dict('records'),'caveat':'regional ExtraTrees audit only; no spatial EOF/AMSR2/iQuam scores; original historical 18 groups not located; no claim of global bounds or original root-cause resolution'}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
manifest={p.name:digest(p) for p in OUT.iterdir() if p.is_file() and p.name!='manifest.json'}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(summary,indent=2),flush=True)
