import numpy as np,pandas as pd,sys,json,shapely,hashlib
from netCDF4 import Dataset,num2date
from shapely.geometry import shape
from pathlib import Path
root=Path(sys.argv[1])
for folder,name in [('ocean','DATA'),('ice','ICE'),('forcing','FLUX')]:
 for row in pd.read_csv(name+'_MANIFEST.csv').itertuples(index=False,name=None):
  f=root/folder/('mask.json' if not row[0] else (row[1] if folder=='forcing' else '')+str(row[0])+'.nc')
  assert hashlib.sha256(f.read_bytes()).hexdigest()==row[-1 if folder=='forcing' else 2]
def read(f,k,y):
 with Dataset(f) as d:
  t=d['time'];dt=num2date(t[:],t.units);dates=pd.date_range(str(y),f'{y}-12-31')
  assert [i.strftime('%Y%m%d') for i in dt]==list(dates.strftime('%Y%m%d')),(f,len(dt))
  x,v=np.meshgrid(d['lon'][:].data,d['lat'][:].data)
  return x,v,d[k][:].astype(float).filled(np.nan)
g=shape(json.load(open(root/'ocean/mask.json'))['features'][0]['geometry'])
T=[];I=[];qc=[]
for y in range(1982,2026):
 X,Y,A=read(root/f'ocean/{y}.nc','sst',y);U,V,B=read(root/f'ice/{y}.nc','icec',y)
 assert np.array_equal(X,U) and np.array_equal(Y,V)
 m=shapely.contains_xy(g,X,Y)&np.isfinite(A[0])
 if y==1982:x=X[m];v=Y[m];mask=m
 assert np.array_equal(X[mask],x) and np.array_equal(Y[mask],v)
 T.append(A[:,mask]);I.append(B[:,mask]>=.15)
 qc.append([y,len(A),m.sum(),(m!=mask).sum(),np.isnan(T[-1]).sum(),np.nanmin(T[-1]),np.nanmax(T[-1]),I[-1].sum()])
pd.DataFrame(qc,columns='year days cells mask_diff missing min max ice_flags'.split()).to_csv('results/qc.csv',index=False)
T=np.vstack(T);I=np.vstack(I);assert np.isfinite(T).all() and T.min()>=-2 and T.max()<40
region=np.where((v>=37.5)&(x<121.15-.2*(v-38.5)),0,np.where(v>=37,1,2))
a=np.load('../phase_10a_figure_reconstruction/source_data/etopo_shelf.npz')
depth=np.array([-np.nanmedian(a['z'][np.ix_(abs(a['y']-j)<.125,abs(a['x']-i)<.125)]) for i,j in zip(x,v)])
w=np.cos(np.radians(v));W=np.array([w*(region==r) for r in range(3)]+[w]);W/=W.sum(1)[:,None]
np.savez(root/'daily.npz',T=T,I=I,W=W,region=region,x=x,y=v,depth=depth)
print(T.shape,np.bincount(region),T.min(),T.max(),I.sum(),np.sum(depth<=0))
out=[]
for year in range(2015,2025):
 d={}
 for k in 'dswrf uswrf dlwrf ulwrf shtfl lhtfl uwnd vwnd'.split():
  U,V,Z=read(root/f'forcing/{k}{year}.nc',k,year)
  z=Z[:,abs(V[:,0,None]-v).argmin(0),abs(U[0,:,None]-x).argmin(0)]
  d[k]=z
 Q=d['dswrf']-d['uswrf']+d['dlwrf']-d['ulwrf']-d['shtfl']-d['lhtfl']
 out.append(np.c_[Q@W.T,np.hypot(d['uwnd'],d['vwnd'])@W.T])
np.save(root/'forcing.npy',np.vstack(out))
