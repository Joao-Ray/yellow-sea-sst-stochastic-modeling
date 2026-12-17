from pathlib import Path
import json,hashlib,urllib.request,concurrent.futures
cache=Path('../../../ocean10')
cache.mkdir(exist_ok=True)
def fetch(args):
    name,month,var,d=args
    w,e,s,n=json.load(open("protocol.json"))["regions"][name]
    path=cache/f"{name}_{month}_{var}_{d}.nc"
    url=f"https://tds.hycom.org/thredds/ncss/GLBy0.08/expt_93.0?var={var}&north={n}&south={s}&west={w}&east={e}&time_start=2024-{month}-01T00:00:00Z&time_end=2024-{month}-{'31' if month=='08' else '29'}T00:00:00Z&vertCoord={d}&timeStride=8&accept=netcdf4"
    try:
        if not path.exists():
            data=urllib.request.urlopen(url,timeout=55).read()
            assert data.startswith(b'\x89HDF')
            path.write_bytes(data)
        result=hashlib.sha256(path.read_bytes()).hexdigest()
    except Exception as err:
        result=repr(err)
    print(path.name,result,url,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    list(pool.map(fetch,[(r,m,v,d) for v,d in [('water_temp',0),('water_u',0),('water_v',0),('water_temp',10),('salinity',0)] for m in ['08','02'] for r in ['Shelf','NorthSeaWide']]))
