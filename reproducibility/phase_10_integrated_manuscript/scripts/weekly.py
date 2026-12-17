from pathlib import Path
import urllib.request,hashlib,concurrent.futures
def download(spec):
    area,m,v,d,day=spec
    w,e,s,n=(122,124,35,37) if area=='Shelf' else (1,3,55,57)
    p=Path(f'../../../ocean10/{area}_{m}_{v}_{d}_{day}.nc')
    url=f'https://tds.hycom.org/thredds/ncss/GLBy0.08/expt_93.0?var={v}&north={n}&south={s}&west={w}&east={e}&time_start=2024-{m}-01T00:00:00Z&time_end=2024-{m}-07T00:00:00Z&vertCoord={d}&timeStride=8&accept=netcdf4'
    url=url.replace('-01T',f'-{day:02d}T').replace('-07T',f'-{min(day+6,31 if m=="08" else 29):02d}T')
    try:
        b=urllib.request.urlopen(url,timeout=30).read()
        assert b.startswith(b'\x89HDF')
        p.write_bytes(b)
        result=hashlib.sha256(b).hexdigest()
    except Exception as e: result=repr(e)
    print(p.name,result,url,flush=True)
items=[(r,m,v,d,k) for r,m in [('Shelf','08'),('NorthSeaWide','08'),('Shelf','02'),('NorthSeaWide','02')] for v,d in [('water_temp',0),('water_u',0),('water_v',0),('water_temp',10),('salinity',0)] if not (r=='Shelf' and m=='08' and v=='water_temp' and d==0) for k in (range(1,32,7) if m=='08' else [1])]
with concurrent.futures.ThreadPoolExecutor(4) as ex:
    list(ex.map(download,items))
