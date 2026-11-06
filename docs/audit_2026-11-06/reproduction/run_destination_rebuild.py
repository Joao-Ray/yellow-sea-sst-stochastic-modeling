"""Post-outcome reconstruction, not a new preregistration or model fit."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np,pandas as pd
from src import destination_validation as d
parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
if a.output.exists():raise ValueError('output must not already exist')
original=d.OUTPUT
old=json.loads(d.FROZEN.read_text())
d.OUTPUT=a.output/'outputs';d.REVIEWED=a.output/'records';d.FROZEN=d.REVIEWED/'replication_record.json'
d.prepare()
new=np.load(d.OUTPUT/'locked_forecasts.npz');saved=np.load(original/'locked_forecasts.npz')
rows=[]
for h in [1,7,30]:
 for model in old['models']:
  x=d.forecast(new,model,h);y=d.forecast(saved,model,h)
  rows.append({'domain':'northern_ecs','horizon_days':h,'model':model,'n_forecasts':x.size,'max_abs_difference':float(abs(x-y).max()),'within_tolerance':bool(np.all(abs(x-y)<=1e-10)),'scope':'grid-seasonal refit and projection from archived regional forecasts; no regional-model retraining'})
O=Path(__file__).resolve().parent
pd.DataFrame(rows).to_csv(O/'destination_rebuild_checks.csv',index=False)
(O/'destination_rebuild_record.json').write_text(json.dumps({'scope':'post-outcome reconstruction only; not a new lock','archived_npz_sha256':hashlib.sha256((original/'locked_forecasts.npz').read_bytes()).hexdigest(),'new_npz_sha256':hashlib.sha256((d.OUTPUT/'locked_forecasts.npz').read_bytes()).hexdigest(),'max_abs_difference':max(r['max_abs_difference'] for r in rows),'comparisons':len(rows)},indent=2)+'\n')
print('done',len(rows),'max',max(r['max_abs_difference'] for r in rows))
