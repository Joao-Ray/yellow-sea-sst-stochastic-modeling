from base import *
import h5py
from scipy.spatial import cKDTree
def xyz(a,b):
 a,b=np.radians(a),np.radians(b)
 return np.c_[np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]
tree=cKDTree(xyz(x,y))
records=[]
for path in sorted((root/'external').glob('*.nc')):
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
a=pd.DataFrame(records,columns='date source passage cell temp'.split()).groupby(['date','source','passage','cell']).temp.mean().reset_index()
out=[]
for yr,g in a.groupby(a.date.dt.year):
 for h in [1,7,30]:
  p=np.load(root/f'pred/{yr}_{h}.npz')
  for model in p.files:
   z=p[model]
   for (dt,src,ps),u in g.groupby(['date','source','passage']):
    e=z[dt.day_of_year-1,u.cell]-u.temp
    out.append([dt,src,ps,h,model,len(u),np.average(e**2,weights=W[-1,u.cell]),np.average(e,weights=W[-1,u.cell])])
r=pd.DataFrame(out,columns='date source pass h model cells mse bias'.split())
r.to_csv('results/external_daily.csv',index=False)
g=r.groupby(['source','pass','h','model']).agg(days=('date','size'),cells=('cells','sum'),rmse=('mse',lambda z:np.sqrt(z.mean())),bias=('bias','mean'))
g.to_csv('results/external.csv');print(g.query("h==30"))
