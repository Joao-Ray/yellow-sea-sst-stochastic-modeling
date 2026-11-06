"""Independent checks of archived daily arithmetic, not raw observation re-extraction."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
d=pd.read_csv(root/'data/processed/publication/loss_decomposition_daily.csv')
s=pd.read_csv(root/'data/processed/publication/skill_transfer_daily.csv')
checks={
 'daily_rows_decomposition':len(d), 'daily_rows_advantage':len(s),
 'loss_identity_max_abs_celsius2':float(np.max(np.abs(d.external_mse-d.analysis_forecast_mse-d.product_discrepancy_mse-d.interaction))),
 'aggregation_identity_max_abs_celsius2':float(np.max(np.abs(d.external_mse-d.external_mean_error_squared-d.external_spatial_error_variance))),
 'advantage_identity_max_abs_celsius2':float(np.max(np.abs(s.advantage_external-s.advantage_analysis-s.discrepancy_perturbation))),
 'same_key_order':d[['date','pass','horizon_days','model','n_cells']].equals(s[['date','pass','horizon_days','model','n_cells']]),
 'scope':'Current independent recomputation from archived daily CSV terms; not a new extraction or independent physical validation.',
 'tolerance_celsius2':1e-10,
}
for k,v in checks.items():
 if 'max_abs' in k: assert v<1e-10,(k,v)
assert checks['same_key_order']
agg=s.groupby(['pass','horizon_days','model']).agg(advantage_analysis=('advantage_analysis','mean'),advantage_external=('advantage_external','mean'),discrepancy_perturbation=('discrepancy_perturbation','mean')).reset_index()
agg['sign_reversal']=(agg.advantage_analysis*agg.advantage_external)<0
agg.to_csv(out/'verified_advantage_identity.csv',index=False)
(out/'identity_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2))
