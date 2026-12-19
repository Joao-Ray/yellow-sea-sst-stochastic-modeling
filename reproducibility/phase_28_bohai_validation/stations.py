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
    version=2 if d.year<=2024 or d==pd.Timestamp('2026-03-01') else 1
    url=f'https://star.nesdis.noaa.gov/pub/socd/sst/iquam/v2.10/{d:%Y%m}-STAR-L2i_GHRSST-SST-iQuam-V2.10-v01.0-fv0{version}.0.nc'
    with tempfile.NamedTemporaryFile() as tmp:
        r=subprocess.run(['curl','-fsSL','--retry','1','--max-time','300',url,'-o',tmp.name],capture_output=True)
        if r.returncode:
            return [url,'missing',0,0,0,0],[]
        with h5py.File(tmp.name) as f:
            obs=list(insitu(f,d))
        digest=hashlib.file_digest(tmp,'sha256').hexdigest()
    bohai=[(t,j,val) for t,src,j,k,val in obs if q.region.iat[j]==0]
    print(d,len(obs),len(bohai),flush=True)
    return [url,digest,len(obs),len(bohai),len(set(a[1] for a in bohai)),len(set(a[0] for a in bohai))],bohai

with ThreadPoolExecutor(2) as pool:
    log,rows=zip(*pool.map(read,[pd.Timestamp(y,m,1) for y in range(2026,2022,-1) for m in [3,4,5]]))
pd.DataFrame(log,columns='url sha256 shelf_records bohai_records cells days'.split()).to_csv('station_sources.csv',index=False)
pd.DataFrame([i for arr in rows for i in arr],columns=['date','cell','sst']).groupby(['date','cell']).sst.mean().to_csv('in_situ.csv')
