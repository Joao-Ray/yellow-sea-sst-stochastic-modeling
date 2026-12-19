from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd,subprocess,sys,hashlib,h5py
D=Path(__file__).resolve().parent
dates=[d for d in pd.date_range('2024-01-01','2024-12-31') if d.month in (1,4,7,10)]
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
def get(d):
 name=f'RSS_AMSR2_ocean_L3_daily_{d:%Y-%m-%d}_v08.2.nc'
 url='https://data.remss.com/amsr2/ocean/L3/v08.2/daily/2024/'+name
 f=root/name
 if not f.exists():
  part=f.with_suffix('.part')
  p=subprocess.run(['curl','-fsSL','--max-time','240','--retry','1',url,'-o',str(part)],capture_output=True)
  if p.returncode or not h5py.is_hdf5(part):
   print(name,p.returncode,p.stderr[:90],flush=True);return [d,url,'missing',0]
  part.replace(f)
 print(name,'ok',flush=True)
 return [d,url,hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size]
with ThreadPoolExecutor(10) as pool:
 out=list(pool.map(get,dates))
pd.DataFrame(out,columns=['date','url','sha256','bytes']).to_csv(D.parent/'analysis'/'coverage.csv',index=False)
