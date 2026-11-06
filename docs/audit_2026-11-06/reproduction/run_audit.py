"""Read-only archive audit. Run from repository root; outputs only beside this script."""
from pathlib import Path
import hashlib, importlib.metadata, json, os, platform, subprocess, time
import joblib
import numpy as np
import pandas as pd
from src.models.process_transfer import feature_matrix, fit_increment
from src.models.anomaly_transfer import fit_climate, design, decode
from src.models.seasonal import fit_seasonal

OUT=Path(__file__).resolve().parent
TOL=json.loads((OUT/'protocol.json').read_text())['absolute_tolerance_celsius']
BASE=Path('data/processed')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return pd.read_csv(p,float_precision='round_trip',low_memory=False)
def save(name,x):
    pd.DataFrame(x).to_csv(OUT/name,index=False)
def env():
    from threadpoolctl import threadpool_info
    return {'python':platform.python_version(),'platform':platform.platform(),'packages':{x.metadata['Name']:x.version for x in importlib.metadata.distributions()},'threadpools':threadpool_info(),'env':{k:os.environ.get(k) for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']},'local_git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'working_source_sha256':{str(p):sha(p) for p in sorted(Path('src').rglob('*.py'))},'config_sha256':{str(p):sha(p) for p in sorted(Path('configs').glob('*.json'))},'protocol_sha256':sha(OUT/'protocol.json'),'tolerance':TOL}
(OUT/'environment.json').write_text(json.dumps(env(),indent=2)+'\n')
input_hashes={}
score_rows=[]; matrix=[]
metric_names={'n','n_days','n_platform_days','n_records','n_cell_day_pairs','mse','rmse','mae','bias','bias_celsius','baseline_rmse','skill_vs_grid_anomaly_persistence','skill_vs_frozen_anomaly_projection','coverage_calibrated','width_calibrated_celsius','n_calibration','coverage_gaussian','width_gaussian_celsius','rmse_skill_vs_persistence','skill_ci_lower','skill_ci_upper','bootstrap_replicates_valid'}
# Each row is checked on its exact recorded grouping. No pooling of cells as iid samples.
for phase in ['research','process_transfer','anomaly_transfer','confirmation','insitu','destination_validation','validation','publication']:
    folder=BASE/phase
    pairs=[]
    if (folder/'predictions.csv').exists():
        if (folder/'yearly_metrics.csv').exists(): pairs.append(('predictions.csv','yearly_metrics.csv'))
        if (folder/'annual_metrics.csv').exists(): pairs.append(('predictions.csv','annual_metrics.csv'))
        pairs.append(('predictions.csv','metrics.csv'))
    if (folder/'daily_scores.csv').exists():
        if (folder/'annual_metrics.csv').exists(): pairs.append(('daily_scores.csv','annual_metrics.csv'))
        if (folder/'metrics.csv').exists(): pairs.append(('daily_scores.csv','metrics.csv'))
    if phase=='destination_validation':
        for kind in ['satellite','buoy']:
            pairs += [(f'{kind}_daily_scores.csv',f'{kind}_annual_metrics.csv'),(f'{kind}_daily_scores.csv',f'{kind}_metrics.csv')]
    # Include all separate aligned/reference/external annual scores where source daily tables exist.
    for metric in folder.glob('*annual_metrics.csv'):
        prefix=metric.name.removesuffix('annual_metrics.csv')
        for candidate in [prefix+'daily_scores.csv',prefix+'predictions.csv']:
            if (folder/candidate).exists() and (candidate,metric.name) not in pairs:
                pairs.append((candidate,metric.name));break
    for predname,metname in pairs:
        pp,mp=folder/predname,folder/metname
        if not mp.exists():continue
        input_hashes[str(pp)]=sha(pp);input_hashes[str(mp)]=sha(mp)
        d=read(pp);m=read(mp)
        if 'split' in d: d=d[d.split.eq('test')].copy()
        d['date']=pd.to_datetime(d.date);d['year']=d.date.dt.year
        if 'predicted' in d: err=d.predicted-d.observed
        elif 'predicted_sst_celsius' in d: err=d.predicted_sst_celsius-d.observed_sst_celsius
        else: err=None
        if err is not None:
            d=d.assign(mse=err**2,mae=abs(err),bias=err)
        keys=[c for c in m if c not in metric_names and c in d]
        lookup={k if isinstance(k,tuple) else (k,):g for k,g in d.groupby(keys,dropna=False,sort=False)}
        for _,r in m.iterrows():
            key=tuple(r[c] for c in keys); q=lookup.get(key)
            if q is None:raise AssertionError((phase,metname,key))
            calc={'rmse':float(np.sqrt(q.mse.mean())),'mse':q.mse.mean(),'n':len(q),'n_days':len(q)}
            for name in ['mae','bias']:
                if name in q:calc[name]=q[name].mean()
            if 'bias' in q:calc['bias_celsius']=q.bias.mean()
            for c,source in [('n_platform_days','n_platforms'),('n_records','n_records'),('n_cell_day_pairs','n_cells')]:
                if source in q:calc[c]=q[source].sum()
            if err is not None and 'calibrated_radius_celsius' in q:
                calc['coverage_calibrated']=float(((q.predicted_sst_celsius-q.observed_sst_celsius).abs()<=q.calibrated_radius_celsius).mean())
            diffs={c:abs(float(r[c])-float(v)) for c,v in calc.items() if c in r and pd.notna(r[c])}
            score_rows.append({'phase':phase,'score_file':str(mp),'daily_file':str(pp),**{c:r[c] for c in keys},'n_daily_rows':len(q),'max_abs_metric_difference':max(diffs.values()),'rmse_difference':diffs.get('rmse',np.nan),'within_tolerance':max(diffs.values())<=TOL,'checked_fields':';'.join(diffs)})
            if 'year' not in keys:
                matrix.append({'phase':phase,'data_version':str(pp)+' sha256:'+input_hashes[str(pp)],'domain':r.get('domain','yellow_bohai' if phase!='destination_validation' else 'northern_ecs'),'horizon_days':r.get('horizon_days'), 'model':r.get('model',r.get('family','')),'representation':r.get('representation',''),'group':r.get('group',''),'fitting':r.get('fitting',''),'fold':r.get('fold',''),'period':r.get('period',''),'target':r.get('target','regional_OISST'),'pass':r.get('pass','all'),'score_status':'current verified within 1e-10' if max(diffs.values())<=TOL else 'unexplained difference','prediction_status':'not rerun in this audit','training_status':'not rerun in this audit','scope':'daily-to-summary verification only','score_evidence':'annual_score_checks.csv'})
save('annual_score_checks.csv',score_rows)
print('SCORES',len(score_rows),'max',max(r['max_abs_metric_difference'] for r in score_rows),flush=True)

predict_rows=[]
def compare(phase,key,q,p,mode):
    p=p.loc[pd.DatetimeIndex(q.date)]
    delta=p.to_numpy()-q.predicted.to_numpy()
    row={'phase':phase,**key,'check':mode,'n_predictions':len(q),'max_abs_prediction_difference':float(abs(delta).max()),'rmse_difference':float(np.sqrt(np.mean((p.to_numpy()-q.observed.to_numpy())**2))-np.sqrt(np.mean((q.predicted-q.observed)**2))),'within_tolerance':bool(np.all(abs(delta)<=TOL))}
    predict_rows.append(row)
    for r in matrix:
        if r['phase']!=phase:continue
        if all(str(r.get(k,''))==str(v) for k,v in key.items() if k not in ['family']):
            if key.get('family')!=r['model']:continue
            r['prediction_status']='within predeclared 1e-10' if row['within_tolerance'] else 'unexplained difference'
            r['prediction_evidence']='prediction_checks.csv'
            r['max_abs_prediction_difference']=row['max_abs_prediction_difference']
            r['scope']='from archived aggregate SST/forcing inputs; not raw download'
            if mode=='refit_fixed_parameters':r['training_status']='current fixed-parameter refit; selection not rerun'
            elif r['training_status']=='not rerun in this audit':r['training_status']='stored model replay only'
    return row

for phase in ['process_transfer','anomaly_transfer']:
    cfg=json.loads(Path('configs',phase+'.json').read_text())
    predictions=read(BASE/phase/'predictions.csv'); predictions['date']=pd.to_datetime(predictions.date)
    sst=read(BASE/'process_transfer'/'regional_sst.csv').set_index('date');sst.index=pd.to_datetime(sst.index)
    weather={d:read(BASE/'process_transfer'/f'{d}_forcing.csv').set_index('date') for d in sst}
    for d in weather:weather[d].index=pd.to_datetime(weather[d].index)
    archive=joblib.load(BASE/phase/'models.joblib')
    models=archive['models'] if phase=='anomaly_transfer' else archive
    climate=archive['climates'] if phase=='anomaly_transfer' else None
    fresh_climate={d:fit_climate(sst[d],weather[d],cfg['train_end']) for d in sst} if phase=='anomaly_transfer' else None
    keys=['domain','fitting','family','group','horizon_days','period']
    if phase=='anomaly_transfer':keys+=['representation']
    fresh={};designs={}
    for values,q in predictions.groupby(keys,sort=False):
        key=dict(zip(keys,values));domain=key['domain'];family=key['family'];group=key['group'];h=int(key['horizon_days']);rep=key.get('representation','raw');mode=key['fitting'];end=cfg['date_end'] if group=='sst' else cfg['forcing_end'];series=sst[domain].loc[:end];forcing=weather[domain].reindex(series.index)
        if mode=='baseline':
            cyc=fit_seasonal(sst[domain].loc[:cfg['train_end']],harmonics=3,trend=True).predict(sst.index)
            p=sst[domain].shift(h)
            if family=='local_anomaly_persistence':p=p+cyc-cyc.shift(h)
            compare(phase,key,q,p,'baseline_recomputed');continue
        training_domain='yellow_bohai' if mode!='destination_local' else 'northern_ecs'
        modelkey=f'{family}__{group}__h{h}__'+('source' if training_domain=='yellow_bohai' else 'local') if phase=='process_transfer' else f'{rep}__{family}__{group}__h{h}__{training_domain}'
        model=models[modelkey]
        if phase=='process_transfer':x,origin=feature_matrix(series,forcing,h,group);target=series
        else:x,origin,target=design(series,forcing,climate[domain],rep,h,group)
        p=model.predict(x,origin)
        if phase=='anomaly_transfer':p=decode(p,climate[domain],rep)
        compare(phase,key,q,p,'archived_model_replay')
        if family=='ridge':
            if modelkey not in fresh:
                ss=sst[training_domain].loc[:end];ff=weather[training_domain].reindex(ss.index)
                if phase=='process_transfer':xx,oo=feature_matrix(ss,ff,h,group);tt=ss
                else:xx,oo,tt=design(ss,ff,fresh_climate[training_domain],rep,h,group)
                fresh[modelkey]=fit_increment(xx,oo,tt,family,model.hyperparameter,cfg['train_end'],cfg['random_seed'],cfg['tree_estimators'])
            if phase=='anomaly_transfer':x,origin,_=design(series,forcing,fresh_climate[domain],rep,h,group)
            pp=fresh[modelkey].predict(x,origin)
            if phase=='anomaly_transfer':pp=decode(pp,fresh_climate[domain],rep)
            compare(phase,key,q,pp,'refit_fixed_parameters')
    print('PREDICT',phase,'rows',len(predict_rows),'fails',sum(not r['within_tolerance'] for r in predict_rows),flush=True)
save('prediction_checks.csv',predict_rows)
save('reproduction_matrix.csv',matrix)
(OUT/'input_hashes.json').write_text(json.dumps(input_hashes,indent=2)+'\n')
(OUT/'summary.json').write_text(json.dumps({'score_rows':len(score_rows),'score_rows_failing_tolerance':sum(not r['within_tolerance'] for r in score_rows),'max_score_difference':max(r['max_abs_metric_difference'] for r in score_rows),'prediction_comparisons':len(predict_rows),'prediction_comparisons_failing_tolerance':sum(not r['within_tolerance'] for r in predict_rows),'max_prediction_difference':max(r['max_abs_prediction_difference'] for r in predict_rows),'matrix_rows':len(matrix)},indent=2)+'\n')
