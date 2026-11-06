"""Rebuild platform inventory and quantify an exact-duplicate processing sensitivity."""
from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd,xarray as xr
from src.insitu import equal_platform_daily
from src.destination_validation import forecast
P=Path('docs/audit_2026-11-06/provenance');P.mkdir(parents=True,exist_ok=True)
def sha(p):
 return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=[];summaries=[];platforms=[];monthly=[];dups=[]
keys=['platform_type','platform_id','time','lat','lon','sst']
for domain,pointfile,cubefile,obscol,cellcol,baseline in [
 ('source','data/processed/insitu/collocations.csv','data/processed/confirmation/locked_forecasts.npz','observed_celsius','cell_index','grid_anomaly_persistence'),
 ('northern_ecs','data/processed/destination_validation/matched_buoy_points.csv','data/processed/destination_validation/locked_forecasts.npz','observed','cell','grid_source_ar1')]:
 q=pd.read_csv(pointfile,dtype={'platform_id':str});q['utc']=pd.Timestamp('1981-01-01')+pd.to_timedelta(q.time,unit='s')
 duplicates=q[q.duplicated(keys,keep=False)].copy();duplicates['domain']=domain;dups.append(duplicates)
 summaries.append({'domain':domain,'point_file':pointfile,'point_sha256':sha(pointfile),'forecast_file':cubefile,'forecast_sha256':sha(cubefile),'n_records':len(q),'n_duplicate_excess':int(q.duplicated(keys).sum()),'n_duplicate_groups':len(duplicates.drop_duplicates(keys)),'n_platform_type_id_pairs':len(q[['platform_type','platform_id']].drop_duplicates()),'missing_depth':True,'source_dataset_field_retained':False})
 for (typ,ident,pas),g in q.groupby(['platform_type','platform_id','pass']):
  platforms.append({'domain':domain,'platform_type':typ,'platform_id':ident,'pass':pas,'utc_min':str(g.utc.min()),'utc_max':str(g.utc.max()),'n_records':len(g),'n_dates':g.date.nunique(),'latitude_min':g.lat.min(),'latitude_max':g.lat.max(),'longitude_min':g.lon.min(),'longitude_max':g.lon.max(),'distance_km_max':g.distance_km.max(),'distance_km_median':g.distance_km.median(),'quality_levels':','.join(map(str,sorted(g.quality_level.unique()))),'depth_status':'not supplied for types 2/4 in inspected iQuam metadata; no assumed depth','overlap_status':'insufficient evidence','overlap_scope':'OISST input or bias correction; no acceptance logs matched','provider':'NOAA/NESDIS/STAR iQuam v2.10; underlying provider unresolved except KMA registry matches','source_points_sha256':sha(pointfile)})
 with np.load(cubefile) as cube:
  date_map={d:i for i,d in enumerate(cube['dates'])};models=sorted(k.removeprefix('delta_') for k in cube if '__' in k and (k.startswith('h') or k.startswith('delta_h')))
  for variant,g in [('original',q),('exact_dedup',q.drop_duplicates(keys))]:
   for pas,v in g.groupby('pass'):
    i=np.array([date_map[d] for d in v.date]);j=v[cellcol].to_numpy(int)
    for target,truth in [('iQuam_buoys',v[obscol].to_numpy(float)),('matched_OISST',cube['analysis'][i,j].astype(float))]:
     for k in models:
      h,model=k.split('__');error=forecast(cube,model,int(h[1:]))[i,j].astype(float)-truth
      daily=equal_platform_daily(v,error)
      rows.append({'domain':domain,'variant':variant,'pass':pas,'target':target,'horizon_days':int(h[1:]),'model':model,'rmse':np.sqrt(daily.mse.mean()),'mae':daily.mae.mean(),'bias':daily.bias.mean(),'n_days':len(daily),'n_records':len(v),'baseline':baseline})
for p in sorted(Path('data/raw/insitu').glob('iquam-*.json')):
 m=json.loads(p.read_text());n=p.with_suffix('.npz');actual=sha(n)
 with np.load(n) as a:
  dates=pd.Timestamp('1981-01-01')+pd.to_timedelta(a['time'],unit='s')
  monthly.append({'month':p.stem.removeprefix('iquam-'),'url':m['source_url'],'subset_path':str(n),'subset_sha256':actual,'sha_matches_sidecar':actual==m['subset_sha256'],'etag':m['source_etag'],'acquired_utc':m['acquired_utc'],'n_subset_records':len(dates),'utc_min':str(dates.min()),'utc_max':str(dates.max()),'product_version_attr':str(m['source_attributes'].get('product_version')),'license_attr':str(m['source_attributes'].get('license')),'depth_retained':'depth' in a,'source_retained':'source' in a})
r=pd.DataFrame(rows)
for ix,g in r.groupby(['domain','variant','pass','target','horizon_days']):
 base=g[g.model.eq(g.baseline.iloc[0])].rmse.iloc[0];r.loc[g.index,'skill']=1-g.rmse/base
paired=r[r.variant.eq('original')].merge(r[r.variant.eq('exact_dedup')],on=['domain','pass','target','horizon_days','model','baseline'],suffixes=('_original','_dedup'))
for c in ['rmse','mae','bias','skill']:paired[c+'_change']=paired[c+'_dedup']-paired[c+'_original']
r.to_csv(P/'duplicate_sensitivity_all_metrics.csv',index=False);paired.to_csv(P/'duplicate_sensitivity_changes.csv',index=False)
pd.concat(dups).to_csv(P/'duplicate_records.csv',index=False)
pd.DataFrame(platforms).to_csv(P/'platform_trace.csv',index=False);pd.DataFrame(monthly).to_csv(P/'iquam_monthly_trace.csv',index=False)
(P/'local_check_summary.json').write_text(json.dumps({'date':'2026-11-06','plan_sha256':sha(P/'duplicate_check_plan.json'),'script_sha256':sha(__file__),'domains':summaries,'iquam_months':len(monthly),'all_month_hashes_match':all(x['sha_matches_sidecar'] for x in monthly),'duplicate_sensitivity_comparisons':len(paired),'max_abs_rmse_change':float(paired.rmse_change.abs().max()),'max_abs_skill_change':float(paired.skill_change.abs().max()),'baseline_skill_sign_reversals':int((np.sign(paired.skill_original)!=np.sign(paired.skill_dedup)).sum()),'all_scoring_day_counts_equal':bool((paired.n_days_original==paired.n_days_dedup).all())},indent=2))
print((P/'local_check_summary.json').read_text())
