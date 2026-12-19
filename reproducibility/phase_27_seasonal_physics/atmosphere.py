"""Sparse ERA5 snapshots. Do not interpret as continuous forcing."""
import json,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from numcodecs import get_codec
import numpy as np
import pandas as pd

base='https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/'
audit={}
def get(key):
    r=subprocess.run(['curl','-fsSL','--retry','1','--max-time','80',base+key],capture_output=True)
    audit[key]=hashlib.sha256(r.stdout).hexdigest() if not r.returncode else 'failed'
    if r.returncode:raise ValueError((key,r.stderr[:100]))
    return r.stdout
fields=['10m_u_component_of_wind','10m_v_component_of_wind','surface_net_solar_radiation','surface_net_thermal_radiation','surface_latent_heat_flux','surface_sensible_heat_flux']
def meta(v):
    return json.loads(get(v+'/.zarray')),json.loads(get(v+'/.zattrs'))
with ThreadPoolExecutor(6) as pool:
    specs=dict(zip(fields+['time','latitude','longitude'],pool.map(meta,fields+['time','latitude','longitude'])))
def decode(v,key):
    s=specs[v][0]
    b=get(v+'/'+key)
    if s['compressor']:b=get_codec(s['compressor']).decode(b)
    return np.frombuffer(b,s['dtype']).reshape(s['chunks'])
for var,(s,a) in specs.items():print(var,s['chunks'],a.get('units'),flush=True)
assert '1900-01-01' in specs['time'][1]['units']
q=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv')
x,y=decode('longitude','0'),decode('latitude','0')
assert np.allclose(x[:2],[0,.25]) and np.allclose(y[:2],[90,89.75])
ix=(q.lon*4).astype(int).values
iy=((90-q.lat)*4).astype(int).values
times=[pd.Timestamp(y,m,15,h) for y in range(2016,2026) for m in [1,4,7,10] for h in [0,6,12,18]]
def sample(item):
    dt,v=item
    t=int((dt-pd.Timestamp('1900-01-01'))/pd.Timedelta(hours=1))
    try:
        g=decode(v,f'{t}.0.0')[0]
        return (g[iy,ix]+g[iy+1,ix]+g[iy,ix+1]+g[iy+1,ix+1])/4
    except ValueError as err:
        print(err,flush=True)
        return np.full(len(q),np.nan)
with ThreadPoolExecutor(8) as pool:
    values=[]
    for i,w in enumerate(pool.map(sample,[(dt,v) for dt in times for v in fields])):
        values.append(w)
        if i%48==47:print(i+1,flush=True)
a=np.array(values).reshape(len(times),6,len(q))
np.savez_compressed('era5.npz',time=np.array(times,dtype='datetime64[h]'),wind=np.hypot(a[:,0],a[:,1]),heat=a[:,2:].sum(1)/3600)
json.dump(dict(base=base,metadata=specs,hashes=audit),open('era5_sources.json','w'),sort_keys=True)
