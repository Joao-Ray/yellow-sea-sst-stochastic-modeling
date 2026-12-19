import csv,hashlib,subprocess,sys,concurrent.futures as cf
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
d=list(csv.DictReader(open('../phase_01_audit/DATA_MANIFEST.csv')))
def get(y):
 u=next(x['url'] for x in d if x['product']=='4303') if y==0 else d[0]['url'].replace('sst.day','icec.day').replace('var=sst','var=icec').replace('2010',str(y)).replace('01-31','12-31')
 f=root/(str(y)+'.nc' if y else 'mask.json')
 if not f.exists():
  t=f.with_suffix('.part')
  if subprocess.call(['curl','-fsSL','--max-time','120','--retry','2',u,'-o',str(t)]):return [y,u,'failed',0]
  t.rename(f)
 return [y,u,hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size]
with cf.ThreadPoolExecutor(4) as pool,open('ICE_MANIFEST.csv','w') as out:
 w=csv.writer(out);w.writerow(['year_0_mask','url','sha256','bytes'])
 for row in pool.map(get,range(1982,2026)):w.writerow(row);out.flush()
