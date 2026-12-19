"""Recover monthly iQuam in situ files. Keep counts and cell-day means only."""
from pathlib import Path
import sys,hashlib,tempfile,subprocess
import numpy as np
import pandas as pd
import h5py
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'../phase_27_seasonal_physics')
from observations import insitu,q
def read(d):
    version={201603: 1, 201604: 1, 201605: 1, 201703: 1, 201704: 2, 201705: 3, 201803: 10, 201804: 11, 201805: 10, 201903: 16, 201904: 14, 201905: 12, 202003: 6, 202004: 7, 202005: 3, 202103: 6, 202104: 4, 202105: 3, 202203: 2, 202204: 3, 202205: 2}[int(d.strftime('%Y%m'))]
    url=f'https://star.nesdis.noaa.gov/pub/socd/sst/iquam/v2.10/{d:%Y%m}-STAR-L2i_GHRSST-SST-iQuam-V2.10-v01.0-fv{version:02d}.0.nc'
    with tempfile.NamedTemporaryFile() as tmp:
        r=subprocess.run(['curl','-fsSL','--retry','1','--max-time','300',url,'-o',tmp.name],capture_output=True)
        if r.returncode:
            return [url,'missing',None,None,None,None],[]
        with h5py.File(tmp.name) as f:
            obs=list(insitu(f,d))
        digest=hashlib.file_digest(tmp,'sha256').hexdigest()
    bohai=[(t,j,val) for t,src,j,k,val in obs if q.region.iat[j]==0]
    print(d,len(obs),len(bohai),flush=True)
    return [url,digest,len(obs),len(bohai),len(set(a[1] for a in bohai)),len(set(a[0] for a in bohai))],bohai

with ThreadPoolExecutor(4) as pool:
    log,rows=zip(*pool.map(read,[pd.Timestamp(y,m,1) for y in range(2016,2023) for m in [3,4,5]]))
pd.DataFrame(log,columns='url sha256 shelf_records bohai_records cells days'.split()).to_csv('station_sources.csv',index=False)
pd.DataFrame([i for arr in rows for i in arr],columns=['date','cell','sst']).groupby(['date','cell']).sst.mean().to_csv('in_situ.csv')
