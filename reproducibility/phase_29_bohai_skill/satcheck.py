"""Reconcile the newly downloaded daily satellite matches with the published cell summaries."""
import pandas as pd,numpy as np,json,sys
from pathlib import Path
src=Path(sys.argv[1])
p=Path('../phase_28_bohai_validation')
cells=pd.read_csv('satellite18.csv')
q=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').query('region==0')
v=pd.read_csv(src/'tags.csv',parse_dates=['date'])
v=v[v.cell.isin(cells.cell)].copy()
assert len(v)==561 and not v.duplicated(['cell','date']).any()
assert v.groupby('cell').size().eq(cells.set_index('cell').days).all()
v.to_csv('sample_days.csv',index=False)
for j in [507,586]:
 w=v[v.cell==j]
 print(j,w.date.dt.month.value_counts().to_dict(),w.sources.str.split('|').explode().value_counts().to_dict())
old=json.load(open(p/'slstr_sources.json'))['sha256']
new=json.load(open('audit_sources.json'))['sha256']
print('changed chunks:',[k for k,b in new.items() if old.get(k)!=b])
if len(sys.argv)>2:
 z=np.load(Path(sys.argv[2])/'origin2026.npz')
 i=pd.DatetimeIndex(z['dates']).get_indexer(v.date)
 j=q.index.get_indexer(v.cell)
 assert min(i.min(),j.min())>=0
 for k in ('origin','bg','target'):v[k]=z[k][i,j]
 v['observed']=v.sst-v.bg
 for n,w in v.groupby('cell'):
  row=cells[cells.cell==n].iloc[0]
  np.testing.assert_allclose([w.origin.corr(w.observed),w.origin.corr(w.target)],[row.external,row.matched],atol=2e-7)
 v.to_csv('daily_audit.csv.gz',index=False,compression={'method':'gzip','mtime':0})
