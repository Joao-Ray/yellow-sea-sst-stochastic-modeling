"""Frozen-scope supplemental check: past-only feature rows and cached raw SST means."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
from src.models.process_transfer import feature_matrix
from src.models.anomaly_transfer import fit_climate,design
from src.process_transfer import region_inputs
OUT=Path(__file__).resolve().parent
sst=pd.read_csv('data/processed/process_transfer/regional_sst.csv',parse_dates=['date'],index_col='date',float_precision='round_trip')
weather={d:pd.read_csv(f'data/processed/process_transfer/{d}_forcing.csv',parse_dates=['date'],index_col='date',float_precision='round_trip') for d in sst}
rows=[]
# Fixed target in validation period; alter every SST value after origin and every
# forcing value after origin-1. This is a code-direction check, not operational latency validation.
target=pd.Timestamp('2024-07-15')
for d in sst:
 s=sst[d].loc[:'2025-12-31']; w=weather[d].reindex(s.index)
 climate=fit_climate(s,w,'2019-12-31')
 for h in [1,7,30]:
  origin=target-pd.Timedelta(days=h)
  changed=s.copy();changed.loc[changed.index>origin]+=100
  changedw=w.copy();changedw.loc[changedw.index>origin-pd.Timedelta(days=1)]+=100
  for rep in ['raw','seasonal_anomaly']:
   for g in ['sst','sst_heat','sst_heat_wind']:
    a,ao,_=design(s,w,climate,rep,h,g)
    b,bo,_=design(changed,changedw,climate,rep,h,g)
    delta=float(np.max(abs(a.loc[target].to_numpy()-b.loc[target].to_numpy())))
    rows.append({'domain':d,'horizon_days':h,'representation':rep,'group':g,'target_date':str(target.date()),'latest_sst_date':str(origin.date()),'latest_forcing_date':str((origin-pd.Timedelta(days=1)).date()),'max_feature_change_after_future_mutation':delta,'origin_change':float(abs(ao.loc[target]-bo.loc[target])),'status':'pass' if delta==0 and ao.loc[target]==bo.loc[target] else 'difference'})
pd.DataFrame(rows).to_csv(OUT/'future_input_mutation.csv',index=False)
means,grids,provenance=region_inputs()
rows=[]
for d in sst:
 diff=means[d]-sst[d]
 rows.append({'domain':d,'n_dates':len(diff),'n_cells':len(grids[d]['lat']),'max_abs_difference_celsius':float(abs(diff).max()),'tolerance':1e-10,'pass':bool((abs(diff)<=1e-10).all()),'origin':'cached source NetCDF + fixed polygon masks -> regional SST; no download rerun'})
pd.DataFrame(rows).to_csv(OUT/'raw_to_regional_checks.csv',index=False)
(OUT/'raw_sst_hashes.json').write_text(json.dumps(provenance,indent=2)+'\n')
print(json.dumps({'feature_mutation_cases':36,'feature_cases_passed':sum(r['status']=='pass' for r in pd.read_csv(OUT/'future_input_mutation.csv').to_dict('records')),'raw_regional_checks':rows},indent=2))
