from netCDF4 import Dataset
import numpy as np,pandas as pd, matplotlib.pyplot as plt,hashlib
from pathlib import Path
rows=[];m=pd.read_csv('DATA_MANIFEST.csv').query("provider_mode=='D'").copy()
for f,k,(a,b,c,d) in zip(['yellow_bohai_2024.nc','kuroshio_extension_2024.nc','NorthSea2024.nc'],['Yellow–Bohai','Kuroshio Extension','North Sea'],[(117,126,32,41),(142,160,32,40),(0,8,54,60)]):
 with Dataset(f) as ds:
  x,y=ds['lon'][:],ds['lat'][:]
  assert np.array_equal(ds['time'][:],81814+np.arange(366))
  t=ds['sst'][:].astype(float).filled(np.nan)[:,(y>=c)&(y<=d)][:,:,(x>=a)&(x<=b)]
  A=t[7:-30];B=2*A-t[:-37];Y=t[37:]
  D=(A-Y)**2-(B-Y)**2
  for i,(v,w) in enumerate(zip(D,.2*abs(B-A))):
   z=np.isfinite(v);s=v[z].mean();r=w[z].mean()
   rows.append([k,i+38,z.sum(),s,r,int(abs(s)>.1),int(abs(s)>.1+r)])
  m=pd.concat([m,pd.DataFrame([dict(filename=f,source=ds.title,sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(),doi='10.25921/RE9P-PT57',QC='native mask, finite triplets',use_in_products='assimilative analysis',original_download='unknown')])],ignore_index=True)
m.to_csv('DATA_MANIFEST.csv',index=False)
v=pd.DataFrame(rows,columns=['area','day','cells','D','radius','nominal','stable']);v.to_csv('regional.csv',index=False)
print(v.groupby('area').mean())
fig,ax=plt.subplots(3,1,figsize=(7,4.8),layout='constrained',sharex=True)
for p,(k,g) in zip(ax,v.groupby('area',sort=False)):
 p.axhspan(-.1,.1,color='#cccccc');p.plot(g.day,g.D,color='#007191',lw=.85);p.set_title(k+'   |   '+str(g.stable.sum())+'/329 stable days',fontsize=9);p.set_ylabel('D (°C²)')
fig.suptitle('OISST v2.1 retrospective scores | no independent tests',fontsize=11)
p.set_xlabel('Day of 2024')
for e in ['png','tiff','svg','pdf']:fig.savefig('Fig6.'+e,dpi=300,**({'pil_kwargs':{'compression':'tiff_lzw'}} if e=='tiff' else {}))
f='glorys_shelf_2024.npz'
a=np.load(f)
print('GLORYS archived shelf median MLD',np.nanmedian(a['mlotst']))
m=pd.concat([m,pd.DataFrame([dict(filename=f,source='GLOBAL_MULTIYEAR_PHY_001_030 monthly 1/12 deg 202311 see glorys_download.json',sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(),QC='finite MLD only',use_in_products='reanalysis',original_download='unknown')])],ignore_index=True)
m.to_csv('DATA_MANIFEST.csv',index=False)
