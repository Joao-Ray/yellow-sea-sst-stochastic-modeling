"""Daily NOAA night/day super-collated ACSPO retrievals and the fixed test year."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,subprocess,calendar,sys
import pandas as pd
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
base='https://coastwatch.noaa.gov/erddap/griddap/noaacwLEOACSPOSSTL3SCDaily.nc'
def get(args):
    year,month=args
    end=calendar.monthrange(year,month)[1]
    f=root/f'leo{year}{month:02d}.nc'
    sel=f'[({year}-{month:02d}-01T12:00:00Z):1:({year}-{month:02d}-{end}T12:00:00Z)][(40.6):1:(37.4)][(117.4):1:(121.4)]'
    query='sea_surface_temperature'+sel+',quality_level'+sel
    if not f.exists():
        tmp=f.with_suffix('.part')
        r=subprocess.run(['curl','-sSfG','--max-time','210','--retry','1',base,'--data-urlencode',query,'-o',tmp],capture_output=True)
        if r.returncode:
            print(f.name,r.stderr[-120:],flush=True)
            return [f.name,base,query,'missing']
        tmp.replace(f)
    print(f.name,f.stat().st_size,flush=True)
    return [f.name,base,query,hashlib.sha256(f.read_bytes()).hexdigest()]
with ThreadPoolExecutor(3) as pool:
    rows=list(pool.map(get,[(yr,mo) for yr in [2026] for mo in [4,5]]))
pd.DataFrame(rows,columns=['file','url','query','sha256']).to_csv('sat_sources.csv',index=False)
