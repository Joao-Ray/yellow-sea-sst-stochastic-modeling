"""Acquire six continuous daily NCEP/NCAR reanalysis fields. Separate transport and decoding."""
import hashlib,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import netCDF4 as nc
import numpy as np
import pandas as pd

root=Path(sys.argv[1])
root.mkdir(exist_ok=True,parents=True)
base='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/surface_gauss/'
fields='uflx vflx'.split()
def get(name):
    f=root/name
    if not f.exists():
        part=root/(name+'.part')
        subprocess.run(['curl','-fsSL','--max-time','160','--retry','3',base+name,'-o',part],check=True)
        part.replace(f)
    return f
files=[f'{v}.sfc.gauss.{yr}.nc' for yr in range(2016,2026) for v in fields]
with ThreadPoolExecutor(5) as pool:
    paths=list(pool.map(get,files))
g=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').query('region==0')
frames=[];manifest=[]
for year in range(2016,2026):
    data={}
    for var in fields:
        f=root/f'{var}.sfc.gauss.{year}.nc'
        with nc.Dataset(f) as ds:
            dates=pd.to_datetime([str(s) for s in nc.num2date(ds['time'][:],ds['time'].units)]).normalize()
            assert dates.equals(pd.date_range(str(year),f'{year}-12-31'))
            lat,lon=ds['lat'][:].data,ds['lon'][:].data
            ij=np.stack([abs(lat[:,None]-g.lat.values).argmin(0),abs(lon[:,None]-g.lon.values).argmin(0)],1)
            nodes,count=np.unique(ij,axis=0,return_counts=True)
            field=ds[var][:].astype(float).filled(np.nan)
            data[var]=field[:,nodes[:,0],nodes[:,1]]
            assert np.isfinite(data[var]).all()
            manifest.append([base+f.name,hashlib.sha256(f.read_bytes()).hexdigest(),ds[var].units,ds[var].long_name])
    frames.append(pd.DataFrame(dict(date=np.repeat(dates,len(nodes)),lat=np.tile(lat[nodes[:,0]],len(dates)),
                       lon=np.tile(lon[nodes[:,1]],len(dates)),cells=np.tile(count,len(dates)),
                       **{v:a.ravel() for v,a in data.items()})))
df=pd.concat(frames)
df.lat=df.lat.astype(float).round(4);df.lon=df.lon.astype(float).round(4)
df=df[df.date.dt.month.between(2,5)].merge(pd.read_csv('../phase_28_bohai_validation/nodes.csv'),on=['lat','lon','cells'])
df.query("land==0").to_csv('stress.csv',index=False)
pd.DataFrame(manifest,columns=['url','sha256','units','description']).to_csv('wind_sources.csv',index=False)
