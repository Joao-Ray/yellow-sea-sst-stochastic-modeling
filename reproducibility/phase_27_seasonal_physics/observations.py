"""Repeat Phase 26 QC on four days per sampled month in adjacent years."""
import hashlib, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import h5py
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

q=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv')
def xyz(x,y):
    x,y=np.deg2rad(x),np.deg2rad(y)
    return np.c_[np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)]
tree=cKDTree(xyz(q.lon,q.lat))
def extract(f,date):
    if date.day:
        x,y=f['lon'][:],f['lat'][:]
        i,j=np.searchsorted(y,q.lat),np.searchsorted(x,q.lon)
        assert np.allclose(y[i],q.lat) and np.allclose(x[j],q.lon)
        for k in range(2):
            temp=f['SST'][k][i,j]
            h=f['time'][k][i,j]
            ok=(temp>=-3)&(temp<=35)&(h>=0)&(h<24)
            for mask in ['land','coast','sea_ice','noobs']:
                ok&=f[mask+'_mask'][k][i,j]==0
            if ok.sum()>=20:
                for n in np.flatnonzero(ok):
                    yield date,'AMSR2',n,k,float(temp[n])
def insitu(f,date):
    lat,lon=f['lat'][:],f['lon'][:]
    v=np.where((lat>31)&(lat<42)&(lon>117)&(lon<128))[0]
    dist,ids=tree.query(xyz(lon[v],lat[v]))
    temp=f['sst'][:][v]-273.15
    flags=f['sst_flags'][:][v]
    ok=(dist*6371<15)&(f['quality_level'][:][v]==5)&np.isin(f['platform_type'][:][v],[2,3,4,6,8])&((flags&1)==0)&(temp>=-2)&(temp<=35)
    times=pd.to_datetime(f['time'][:][v],unit='s',origin='1981-01-01').normalize()
    platform=f['platform_id'][:][v]
    for n in np.flatnonzero(ok):
        if platform[n].strip() and times[n].strftime('%Y%m')==date.strftime('%Y%m'):
            yield times[n],'iQuam',ids[n],int(flags[n]&2>0),float(temp[n])
def get(args):
    date,sat=args
    url=(f'https://data.remss.com/amsr2/ocean/L3/v08.2/daily/{date:%Y}/RSS_AMSR2_ocean_L3_daily_{date:%Y-%m-%d}_v08.2.nc' if sat else
         f'https://star.nesdis.noaa.gov/pub/socd/sst/iquam/v2.10/{date:%Y%m}-STAR-L2i_GHRSST-SST-iQuam-V2.10-v01.0-fv02.0.nc')
    if not sat and date.year==2025 and date.month>1:
        url=url.replace('fv02.0','fv01.0')
    with tempfile.NamedTemporaryFile() as tmp:
        r=subprocess.run(['curl','-fsSL','--retry','1','--max-time','240',url,'-o',tmp.name],capture_output=True)
        if r.returncode or not h5py.is_hdf5(tmp.name):
            print(url,r.stderr[-120:],flush=True)
            return (url,'unavailable',0),[]
        with h5py.File(tmp.name) as f:
            rows=list((extract if sat else insitu)(f,date))
        digest=hashlib.file_digest(tmp,'sha256').hexdigest()
        print(date,sat,len(rows),flush=True)
        return (url,digest,len(rows)),rows
if __name__=="__main__":
    jobs=[(pd.Timestamp(y,m,d or 1),bool(d)) for y in [2023,2025] for m in [1,4,7,10] for d in [0,1,8,15,22]]
    with ThreadPoolExecutor(4) as pool:
        log,parts=zip(*pool.map(get,jobs))
    pd.DataFrame(log,columns=['url','sha256','rows']).to_csv('obs_sources.csv',index=False)
    df=pd.DataFrame([r for rows in parts for r in rows],columns='date product cell pass temp'.split())
    df.groupby(['date','product','cell','pass']).temp.mean().groupby(level=[0,1,2]).mean().to_csv('external.csv.gz',compression={'method':'gzip','mtime':0})
