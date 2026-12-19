"""Seven-day point checks. Summarize archived pairs and rematch common cells."""
import numpy as np,pandas as pd,sys
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent/'analysis'
def rm(x):return np.sqrt(np.mean(np.array(x)**2))
import h5py,hashlib
from scipy.spatial import cKDTree
from test_geo import xyz
z=np.load(D/'daily.npz');x,y,T=z['x'],z['y'],z['T'].astype(float)
tree=cKDTree(xyz(x,y));records=[];audit=[]
for path in sorted(Path(sys.argv[1]).glob('*.nc')):
 with h5py.File(path) as f:
  if path.name.startswith('RSS'):
   dt=pd.Timestamp(path.name.split('_')[-2])
   m=np.searchsorted(f['lat'][:],y);n=np.searchsorted(f['lon'][:],x)
   assert np.allclose(f['lat'][:][m],y) and np.allclose(f['lon'][:][n],x)
   for k,label in enumerate(['ascending','descending']):
    obs=f['SST'][k][m,n];hour=f['time'][k][m,n]
    ok=(obs>=-3)&(obs<=35)&(hour>=0)&(hour<24)
    for key in ['land','coast','sea_ice','noobs']:ok&=f[key+'_mask'][k][m,n]==0
    if ok.sum()>=20:records.extend((dt,'AMSR2',label,r,obs[r],hour[r],0.) for r in np.where(ok)[0])
  else:
   lat=f['lat'][:];lon=f['lon'][:];v=np.where((lat>31)&(lat<42)&(lon>117)&(lon<128))[0]
   dist,indices=tree.query(xyz(lon[v],lat[v]))
   temp=f['sst'][:][v]-273.15;flags=f['sst_flags'][:][v]
   good=(dist*6371<15)&(f['quality_level'][:][v]==5)&np.isin(f['platform_type'][:][v],[2,3,4,6,8])&((flags&1)==0)&(temp>=-2)&(temp<=35)
   times=pd.to_datetime(f['time'][:][v],unit='s',origin='1981-01-01')
   ts=times.normalize();hours=(times-ts).total_seconds().to_numpy()/3600
   ids=f['platform_id'][:][v]
   records.extend((ts[r],'iQuam','day' if flags[r]&2 else 'night',indices[r],temp[r],hours[r],dist[r]*6371) for r in np.where(good)[0] if ids[r].strip() and ts[r].strftime('%Y%m')==path.name[:6])
 audit.append([path.name,hashlib.sha256(path.read_bytes()).hexdigest()])
pd.DataFrame(audit,columns=['file','sha256']).to_csv(O/'all_hash.csv',index=False)
raw=pd.DataFrame(records,columns='date source passage cell temp hour km'.split())
sat=raw[raw.source=='AMSR2'];ins=raw[raw.source=='iQuam']
joined=sat.merge(ins,on=['date','cell'],suffixes=('_sat','_ins'))
joined['gap']=abs(joined.hour_sat-joined.hour_ins)
best=joined.sort_values(['date','cell','gap','km_ins','hour_sat','hour_ins'],kind='stable').drop_duplicates(['date','cell'])
best[['date','cell','temp_sat','temp_ins','gap','km_ins']].to_csv(O/'nearest_time.csv',index=False)
q=raw.groupby(['date','source','passage','cell']).temp.mean().reset_index()
dates=pd.date_range('1982-01-01','2025-12-31');t=np.arange(len(T))/365.2425;ang=2*np.pi*t[:,None]*np.arange(1,7)
H=np.c_[np.ones(len(t)),np.sin(ang),np.cos(ang),t-t.mean()]
n=dates.get_loc('2024-01-01')-30
C=H@np.linalg.lstsq(H[:n],T[:n],rcond=None)[0];Z=T-C;B=Z[:n]
E=np.linalg.eigh(B.T@B)[1][:,-12:];U=Z@E;j=np.arange(14,n-7)
b=(U[j]*U[j+7]).sum(0)/(U[j]**2).sum(0)
ix=dates.get_indexer(q.date);cell=q.cell.to_numpy();q['AP']=Z[ix-7,cell]+C[ix,cell];q['EOFAR']=np.sum(U[ix-7]*b*E[cell],axis=1)+C[ix,cell]
q['climate']=C[ix,cell];q['grid']=T[ix,cell]
q['origin']=Z[ix-7,cell]
u=q.groupby(['date','cell','source']).agg({'temp':'mean','AP':'mean','EOFAR':'mean','climate':'mean','grid':'mean','origin':'mean'}).reset_index()
u.to_csv(O/'pass_means.csv.gz',index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
common=q.groupby(['date','cell']).source.transform('nunique')==2
c=q[common].groupby(['date','cell','source']).agg({'temp':'mean','AP':'mean','EOFAR':'mean'}).reset_index()
c.to_csv(O/'shared.csv',index=False)
print(q.groupby('source').size())
original=pd.read_csv(O/'common.csv',parse_dates=['date'])
z=c[c.date.dt.day==15].reset_index(drop=True)
pd.testing.assert_frame_equal(z,original,atol=1e-8,rtol=1e-8)
print('Phase 25 replicated')
for src,v in c.groupby('source'):
 print(src,len(v),rm(v.temp-v.AP),rm(v.temp-v.EOFAR))
