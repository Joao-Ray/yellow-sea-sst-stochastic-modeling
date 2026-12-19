"""Daily forcing, monthly ocean structure and interannual contrasts. No closure assumption."""
import numpy as np
import pandas as pd
import netCDF4 as nc
from scipy.stats import spearmanr
from pathlib import Path
import subprocess,sys,hashlib
cache=Path(sys.argv[1])
g=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').query('region==0')
df=pd.read_csv(cache/'flux_nodes.csv',parse_dates=['date'])
url='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/land.sfc.gauss.nc'
f=cache/'land'
if not f.exists():subprocess.run(['curl','-fsSL',url,'-o',f],check=True)
with nc.Dataset(f) as d:
    x,y=d['lon'][:].data,d['lat'][:].data
    mask=d['land'][0].data
    assert 'Land' in d['land'].long_name or 'land' in d['land'].long_name
    df['land']=mask[abs(y[:,None]-df.lat.values).argmin(0),abs(x[:,None]-df.lon.values).argmin(0)]
nodes=df[['lat','lon','cells','land']].drop_duplicates()
nodes.to_csv('nodes.csv',index=False)
print(nodes)
Path('mask_source.txt').write_text(url+'\n'+hashlib.sha256(f.read_bytes()).hexdigest()+'\n')
a=df[(df.land==0)&df.date.dt.month.between(2,5)].copy()
nodes=nodes[nodes.land==0]
assert len(nodes)==3 and nodes.cells.sum()==62
assert a.groupby('date').size().eq(3).all() and a.date.nunique()==1203
a['shortwave']=a.dswrf-a.uswrf
a['longwave']=a.dlwrf-a.ulwrf
a['turbulent']=-a.lhtfl-a.shtfl
vars=['shortwave','longwave','turbulent','net']
b=(a[vars].multiply(a.cells,axis=0).groupby(a.date).sum()/nodes.cells.sum())
b['equal']=a.groupby('date').net.mean()
b['central']=a[a.cells==59].set_index('date').net
b['others']=a[a.cells!=59].groupby('date').net.mean()
b['energy_MJ']=b.groupby(b.index.year).net.cumsum()*.0864
b.to_csv('daily.csv',float_format='%.7f')
o=np.load(sys.argv[2])
dates=pd.to_datetime(o['months'])
i=g.index.to_numpy()
m=o['mld'][:,i]
u=o['t0.494'][:,i]
l=o['t9.573'][:,i]
s=pd.DataFrame(dict(month=dates,mld=np.nanmean(m,1),upper=np.nanmean(u,1),delta=np.nanmean(u-l,1))).set_index('month')
s=s[s.index.month.isin([2,3,4,5])].copy()
s['net']=b.net.resample('MS').mean()
s['MJ']=b.net.resample('MS').sum()*.0864
s.to_csv('monthly.csv',float_format='%.7f')
out=[]
for year,t in s.groupby(s.index.year):
    h=b[b.index.year==year]
    # Weight daily flux by fraction between each February observation day
    # and each May observation day, averaged over all day pairs.
    weights=((h.index.month==2)*h.index.day/h.index.days_in_month+
              h.index.month.isin([3,4]).astype(float)+
              (h.index.month==5)*(1-h.index.day/h.index.days_in_month))
    row=dict(year=year,days=len(h),**{k:h[k].sum()*.0864 for k in vars+['central','others','equal']})
    row['mid_MJ']=h.net@weights*.0864
    for k in ['upper','delta','mld']:row[k]=t[k].iloc[-1]-t[k].iloc[0]
    out.append(row)
annual=pd.DataFrame(out)
annual.to_csv('energy.csv',index=False,float_format='%.7f')
results=[]
for k in ['net','mid_MJ','central','equal','others']:
    for v in ['upper','delta','mld']:
        data=annual[[k,v]]
        rho=spearmanr(*data.values.T).statistic
        jack=[spearmanr(*data.drop(i).values.T).statistic for i in data.index]
        results.append([k,v,rho,min(jack),max(jack)])
r=pd.DataFrame(results,columns=['forcing','response','rho','omit_min','omit_max'])
print(r.round(3))
r.to_csv('energy_correlations.csv',index=False,float_format='%.7f')
print(annual.mean().round(2))
