"""Seven-day point checks. Summarize archived pairs and rematch common cells."""
import numpy as np,pandas as pd,sys
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent/'analysis'
def rm(x):return np.sqrt(np.mean(np.array(x)**2))
s=pd.read_csv(O/'station.csv');out=[]
for yr,u in [('All',s),*s.groupby('year')]:
 for k in ['shallow_c','deep_c','analysis']:
  out.append([yr,k,len(u),rm(u.forecast-u[k]),u.origin_anomaly.corr(u[k]-u.climate)])
pd.DataFrame(out,columns=['year','reference','days','rmse','ACC']).to_csv(O/'station_check.csv',index=False)
ext=pd.read_csv(D/'results/external_daily.csv');out=[]
for (src,p,h),t in ext.groupby(['source','pass','h']):
 q=t.pivot(index='date',columns='model',values='mse')[['AP','EOFAR']];assert q.notna().all().all()
 mo=q.index.str[:7];gain=lambda v:100*(1-np.sqrt(v.EOFAR.mean()/v.AP.mean()))
 vals=[gain(q[mo!=m]) for m in mo.unique()]
 out.append([src,p,h,len(q),*np.sqrt(q.mean()).values,gain(q),min(vals),max(vals)])
pd.DataFrame(out,columns='source pass lead dates AP EOFAR gain low high'.split()).to_csv(O/'external.csv',index=False)
if len(sys.argv)<2:sys.exit()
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
    if ok.sum()>=20:records.extend((dt,'AMSR2',label,r,obs[r]) for r in np.where(ok)[0])
  else:
   lat=f['lat'][:];lon=f['lon'][:];v=np.where((lat>31)&(lat<42)&(lon>117)&(lon<128))[0]
   dist,indices=tree.query(xyz(lon[v],lat[v]))
   temp=f['sst'][:][v]-273.15;flags=f['sst_flags'][:][v]
   good=(dist*6371<15)&(f['quality_level'][:][v]==5)&np.isin(f['platform_type'][:][v],[2,3,4,6,8])&((flags&1)==0)&(temp>=-2)&(temp<=35)
   ts=pd.to_datetime(f['time'][:][v],unit='s',origin='1981-01-01').normalize()
   ids=f['platform_id'][:][v]
   records.extend((ts[r],'iQuam','day' if flags[r]&2 else 'night',indices[r],temp[r]) for r in np.where(good)[0] if ids[r].strip() and ts[r].strftime('%Y%m')==path.name[:6])
 audit.append([path.name,hashlib.sha256(path.read_bytes()).hexdigest()])
pd.DataFrame(audit,columns=['file','sha256']).to_csv(O/'external_hash.csv',index=False)
q=pd.DataFrame(records,columns='date source passage cell temp'.split()).groupby(['date','source','passage','cell']).temp.mean().reset_index()
dates=pd.date_range('1982-01-01','2025-12-31');t=np.arange(len(T))/365.2425;ang=2*np.pi*t[:,None]*np.arange(1,7)
H=np.c_[np.ones(len(t)),np.sin(ang),np.cos(ang),t-t.mean()]
n=dates.get_loc('2024-01-01')-30
C=H@np.linalg.lstsq(H[:n],T[:n],rcond=None)[0];Z=T-C;B=Z[:n]
E=np.linalg.eigh(B.T@B)[1][:,-12:];U=Z@E;j=np.arange(14,n-7)
b=(U[j]*U[j+7]).sum(0)/(U[j]**2).sum(0)
ix=dates.get_indexer(q.date);cell=q.cell.to_numpy();q['AP']=Z[ix-7,cell]+C[ix,cell];q['EOFAR']=np.sum(U[ix-7]*b*E[cell],axis=1)+C[ix,cell]
common=q.groupby(['date','cell']).source.transform('nunique')==2
c=q[common].groupby(['date','cell','source']).agg({'temp':'mean','AP':'mean','EOFAR':'mean'}).reset_index()
c.to_csv(O/'common.csv',index=False)
print(q.groupby('source').size(),c.groupby(['source','date']).size())
for src,v in c.groupby('source'):
 print(src,len(v),rm(v.temp-v.AP),rm(v.temp-v.EOFAR))
