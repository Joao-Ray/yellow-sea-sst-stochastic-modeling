import pandas as pd,numpy as np
from netCDF4 import Dataset
from pathlib import Path
from hashlib import sha256
ds=Dataset('CA.nc')
assert np.array_equal(ds['time'][:],81814+np.arange(366))
dates=pd.date_range('2024-01-01',periods=366)
rows=[];out=[];raw=[]
for st in ['46026','46013']:
 f=st+'.gz'
 t=pd.read_csv(f,sep=r'\s+',skiprows=[1])
 assert (t['#YY']==2024).all()
 t.index=pd.to_datetime(dict(year=t['#YY'],month=t.MM,day=t.DD,hour=t.hh,minute=t.mm))
 assert t.index.is_unique
 x=t.WTMP.where(t.WTMP.between(-2,40))
 print(st,len(x),x.count())
 raw.append([f,'https://www.ndbc.noaa.gov/data/historical/stdmet/'+st+'h2024.txt.gz',x.count()])
 if not x.count():continue
 h=x.resample('h').mean()
 daily=h.resample('D').mean().where(h.resample('D').count()>=18).reindex(dates)
 for i,j in [(1,3),(2,3),(1,2),(2,2)]:
  v=ds['sst'][:,i,j].astype(float).filled(np.nan)
  r=pd.Series(v,index=dates)-daily
  lab=f'{ds["lat"][i]:.3f}/{ds["lon"][j]-360:.3f}'
  for dt,y,z in zip(dates,daily,v):rows.append([lab,dt,y,z,z-y])
  for mode,s in [('raw',r),('monthly',r-r.groupby(r.index.month).transform('mean'))]:
   for k in [1,2,3,7,14,30]:
    a=pd.concat([s,s.shift(k)],axis=1).dropna()
    out.append([lab,mode,k,len(a),s.count(),s.mean(),s.std(),s.autocorr(k),.5*(s-s.shift(k)).pow(2).mean()])
raw.append(['CA.nc',Path('request.txt').read_text().strip(),366])
pd.DataFrame([[*a,sha256(Path(a[0]).read_bytes()).hexdigest()] for a in raw],columns=['file','url','valid_readings_or_days','sha256']).to_csv('manifest.csv',index=False)
pd.DataFrame(rows,columns=['grid','day','buoy','oisst','difference']).to_csv('daily.csv',index=False)
d=pd.DataFrame(out,columns='grid mode lag pairs days mean sd corr variogram'.split());d.to_csv('lags.csv',index=False)
print(d.query('lag in [1,7]').round(4).to_string(index=False))
