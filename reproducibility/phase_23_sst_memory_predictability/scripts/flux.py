import csv,sys,subprocess,hashlib,concurrent.futures as cf
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
urls=[r['url'] for r in csv.DictReader(open('../phase_01_audit/DATA_MANIFEST.csv')) if r['product']=='R1' and '2010.nc' in r['url']]
def get(item):
 y,url=item;name=url.split('/')[-1].split('.')[0];f=root/f'{name}{y}.nc'
 u=url.replace('downloads.psl.noaa.gov/','psl.noaa.gov/thredds/ncss/grid/').replace('2010',str(y))+f'?var={name}&north=43&south=30&east=130&west=115&time_start={y}-01-01T00%3A00%3A00Z&time_end={y}-12-31T23%3A59%3A59Z&accept=netcdf4'
 if not f.exists():
  if subprocess.call(['curl','-fsSL','--max-time','90','--retry','1',u,'-o',str(f)+'.part']):return [y,name,u,'failed']
  Path(str(f)+'.part').rename(f)
 return [y,name,u,hashlib.sha256(f.read_bytes()).hexdigest()]
with cf.ThreadPoolExecutor(3) as pool,open('FLUX_MANIFEST.csv','w') as out:
 w=csv.writer(out);w.writerow(['year','name','url','sha256'])
 for row in pool.map(get,[(y,u) for y in range(2024,2014,-1) for u in urls]):w.writerow(row);out.flush()
