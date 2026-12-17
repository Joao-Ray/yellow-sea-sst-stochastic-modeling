from pathlib import Path
import urllib.request,hashlib,concurrent.futures
def part(day):
    p=Path(f'../../../ocean10/sst{day}.nc')
    url=f'https://tds.hycom.org/thredds/ncss/GLBy0.08/expt_93.0?var=water_temp&north=37&south=35&west=122&east=124&time_start=2024-08-{day:02d}T00:00:00Z&time_end=2024-08-{min(day+6,31):02d}T00:00:00Z&vertCoord=0&timeStride=8&accept=netcdf4'
    try:
        b=urllib.request.urlopen(url,timeout=45).read()
        assert b.startswith(b'\x89HDF')
        p.write_bytes(b)
        result=hashlib.sha256(b).hexdigest()
    except Exception as e: result=repr(e)
    print(day,result,url,flush=True)
with concurrent.futures.ThreadPoolExecutor(2) as ex:
    list(ex.map(part,range(1,32,7)))
