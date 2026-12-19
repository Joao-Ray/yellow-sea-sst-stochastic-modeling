import numpy as np,pandas as pd,sys
from pathlib import Path
root=Path(sys.argv[1])
s=np.load(root/'salt.npz');o=np.load(root/'ocean.npz')
g=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').query('region==0')
assert np.array_equal(o['months'],s['months'])
for k in ['x','y']: np.testing.assert_array_equal(o[k][g.index],s[k])
parts=[]
for i,m in enumerate(o['months']):
 if int(m[-2:]) not in [2,3,4,5]:continue
 w=pd.DataFrame(dict(month=m,cell=g.index,x=s['x'],y=s['y'],mld=o['mld'][i,g.index]))
 for z in ['0.494','9.573']:
  w['t'+z]=o['t'+z][i,g.index];w['s'+z]=s['s'+z][i]
 parts.append(w)
pd.concat(parts).to_csv('layers.csv.gz',index=False,compression={'method':'gzip','mtime':0})
