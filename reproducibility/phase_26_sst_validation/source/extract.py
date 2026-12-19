"""Extract 651 native grid cells from NOAA PSL NCSS annual netCDF. libnetcdf or netCDF4."""
from pathlib import Path
import numpy as np, pandas as pd,hashlib,sys
D=Path(__file__).resolve().parent
def load(f):
 try:import netCDF4 as nc
 except ImportError:nc=None
 if nc:
  with nc.Dataset(f) as ds:return [np.asarray(ds[k][:],float) for k in ('lon','lat','time','sst')]
 import ctypes as c,ctypes.util
 L=c.CDLL(c.util.find_library('netcdf'));idx=c.c_int()
 def call(s,*args):
  if getattr(L,'nc_'+s)(idx,*args)!=0:raise ValueError((f,s))
 if L.nc_open(str(f).encode(),0,c.byref(idx)):raise ValueError(f)
 out=[]
 for name in (b'lon',b'lat',b'time',b'sst'):
  j=c.c_int();call('inq_varid',name,c.byref(j));dims=(c.c_int*1024)();nd=c.c_int();call('inq_varndims',j,c.byref(nd));call('inq_vardimid',j,dims);shape=[]
  for k in dims[:nd.value]:
   n=c.c_size_t();call('inq_dimlen',k,c.byref(n));shape.append(n.value)
  a=np.empty(shape,'d');call('get_var_double',j,a.ctypes.data_as(c.POINTER(c.c_double)));out.append(a)
 call('close');return out
if __name__=='__main__':
 root=Path(sys.argv[1]);q=pd.read_csv(D/'results/link_grid.csv').query('year==2016').sort_values(['lat','lon']);allT=[];log=[]
 for yr in range(1982,2026):
  f=root/f'{yr}.nc';x,y,t,T=load(f)
  assert T.shape==(len(t),len(y),len(x))
  assert (pd.Timestamp('1800-01-01')+pd.to_timedelta(t,'D')==pd.date_range(str(yr),f'{yr}-12-31')).all()
  temp=T[:,pd.Index(y).get_indexer(q.lat),pd.Index(x).get_indexer(q.lon)]
  assert q.lat.isin(y).all() and q.lon.isin(x).all() and (temp>-5).all() and (temp<40).all()
  allT.append(temp.astype('f4'));log.append([yr,len(t),f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest(),hashlib.sha256(temp.astype('<f4').tobytes()).hexdigest()])
 np.savez_compressed(D/'daily.npz',T=np.vstack(allT),x=q.lon.values,y=q.lat.values)
 pd.DataFrame(log,columns='year days bytes sha256 cell_float32_sha256'.split()).to_csv(D/'download.csv',index=False)
