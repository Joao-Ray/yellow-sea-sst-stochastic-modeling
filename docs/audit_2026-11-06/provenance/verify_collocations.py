"""Audit all frozen buoy collocations against source-indexed original regional subsets."""
from pathlib import Path
import json,numpy as np,pandas as pd
P=Path('docs/audit_2026-11-06/provenance');results=[]
for domain,filename,cubefile,idxcol in [('source','data/processed/insitu/collocations.csv','data/processed/confirmation/locked_forecasts.npz','cell_index'),('northern_ecs','data/processed/destination_validation/matched_buoy_points.csv','data/processed/destination_validation/locked_forecasts.npz','cell')]:
 points=pd.read_csv(filename,dtype={'platform_id':str});points['month']=points.date.str[:7].str.replace('-','')
 count=0;maxdist=0.;equality={k:True for k in ['lat','lon','sst','time','quality_level','platform_type','platform_id','iquam_flags','sst_flags']};all_nearest=True;all_dates=True;all_qc=True;all_pass=True;orig_source_indices_unique=True;all_independent_radius=True;all_independent_source_exclusion=True;max_source_distance_difference=0.
 with np.load('data/processed/confirmation/locked_forecasts.npz') as source_cube:
  source_lat=np.deg2rad(source_cube['lat']);source_lon=np.deg2rad(source_cube['lon'])
 with np.load(cubefile) as c:
  clat=np.deg2rad(c['lat']);clon=np.deg2rad(c['lon'])
  for month,g in points.groupby('month'):
   with np.load('data/raw/insitu/iquam-'+month+'.npz') as r:
    inv={int(x):i for i,x in enumerate(r['source_index'])};ix=np.array([inv[int(x)] for x in g.source_index])
    orig_source_indices_unique &= len(inv)==len(r['source_index'])
    for k in equality:
     ref=r[k][ix];got=g[k].to_numpy()
     if k in ['lat','lon','sst']:got=got.astype(ref.dtype)
     equality[k]&=bool(np.array_equal(got,ref))
    utc=pd.DatetimeIndex(pd.Timestamp('1981-01-01')+pd.to_timedelta(r['time'][ix],unit='s'))
    all_dates &= bool((utc.strftime('%Y-%m-%d')==g.date.to_numpy()).all())
   lat=np.deg2rad(g.lat.to_numpy());lon=np.deg2rad(g.lon.to_numpy())
   a=np.sin((lat[:,None]-clat)/2)**2+np.cos(lat[:,None])*np.cos(clat)*np.sin((lon[:,None]-clon)/2)**2
   dis=2*6371.0088*np.arctan2(np.sqrt(np.clip(a,0,1)),np.sqrt(np.clip(1-a,0,1)))
   nearest=dis.argmin(axis=1);all_nearest &= bool((nearest==g[idxcol].to_numpy()).all());md=dis[np.arange(len(g)),nearest]
   maxdist=max(maxdist,float(np.max(abs(md-g.distance_km.to_numpy()))))
   all_independent_radius &= bool((md<=20).all())
   if domain=='northern_ecs':
    sa=np.sin((lat[:,None]-source_lat)/2)**2+np.cos(lat[:,None])*np.cos(source_lat)*np.sin((lon[:,None]-source_lon)/2)**2
    sd=(2*6371.0088*np.arctan2(np.sqrt(np.clip(sa,0,1)),np.sqrt(np.clip(1-sa,0,1)))).min(axis=1)
    all_independent_source_exclusion &= bool((sd>20).all())
    max_source_distance_difference=max(max_source_distance_difference,float(np.max(abs(sd-g.source_distance_km.to_numpy()))))
   all_qc &= bool(((g.quality_level==5)&g.platform_type.isin([2,3,4,6,8])&(g.sst.astype(float)-273.15).between(-2,35)&(g.distance_km<=20)&(g.sst_flags.astype(int)&1).eq(0)&g.platform_id.str.strip().ne('')).all())
   all_pass &= bool((np.where((g.sst_flags.astype(int)&2).eq(0),'nighttime','daytime')==g['pass']).all())
   count+=len(g)
 results.append({'domain':domain,'collocations_checked':count,'original_subset_source_index_unique':bool(orig_source_indices_unique),'all_source_fields_equal_at_original_storage_dtype':equality,'utc_dates_match':bool(all_dates),'nearest_cell_matches':bool(all_nearest),'independent_haversine_atan2_vs_original_arcsin_max_distance_difference_km':maxdist,'all_configured_qc_gates_pass':bool(all_qc),'independent_20km_inclusion_gate_pass':bool(all_independent_radius),'day_night_flags_match':bool(all_pass),'destination_source_distance_gate_pass':bool(all_independent_source_exclusion) if domain=='northern_ecs' else None,'destination_source_distance_max_recomputed_difference_km':max_source_distance_difference if domain=='northern_ecs' else None,'scope':'checks every retained record; does not independently prove completeness of every rejected record or upstream OISST QC'})
(P/'collocation_recheck.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
