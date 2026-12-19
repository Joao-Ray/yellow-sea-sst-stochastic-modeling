import sys,hashlib
import netCDF4 as nc,numpy as np,pandas as pd
q=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').query('region==0')
r=pd.read_csv('../phase_28_bohai_validation/oisst_source.csv').iloc[0]
with nc.Dataset(sys.argv[1]) as d:
 y,x=[pd.Index(d[k][:]).get_indexer(q[k]) for k in ['lat','lon']]
 assert min(y.min(),x.min())>=0
 dates=pd.DatetimeIndex([str(t)[:10] for t in nc.num2date(d['time'][:151],d['time'].units)])
 assert dates.equals(pd.date_range('2026-01-01','2026-05-31'))
 a=d['sst'][:151,y.min():y.max()+1,x.min():x.max()+1][:,y-y.min(),x-x.min()].filled(np.nan)
 h=hashlib.sha256(a.astype('<f4').tobytes()).hexdigest()
 print(h,r.cell_float32)
 assert h==r.cell_float32
v=pd.read_csv('sample_days.csv',parse_dates=['date'])
v['oisst']=a[dates.get_indexer(v.date),q.index.get_indexer(v.cell)]
v['difference']=v.sst-v.oisst
v.to_csv('raw_match.csv',index=False)
print(v.groupby('cell').difference.agg(['min','mean','max']).loc[[507,586]])
