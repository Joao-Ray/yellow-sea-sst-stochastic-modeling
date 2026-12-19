"""Subset monthly GLORYS12 directly at OISST cell centres (nearest native node)."""
import hashlib, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from numcodecs import get_codec

cache=Path(sys.argv[1])
cache.mkdir(exist_ok=True, parents=True)
base=json.load(open('../phase_16/glorys_download.json'))['.zmetadata']['url'].rsplit('/',1)[0]
audit={}
def get(key):
    f=cache/key.replace('/','_')
    if not f.exists():
        p=f.with_suffix('.partial') if '/' not in key else Path(str(f)+'.partial')
        r=subprocess.run(['curl','-fsSL','--retry','2','--max-time','70',base+'/'+key,'-o',str(p)],capture_output=True)
        if r.returncode:
            audit[key]=r.stderr.decode()[-100:].strip()
            print(key,audit[key],flush=True)
            return None
        p.replace(f)
    b=f.read_bytes()
    audit[key]=hashlib.sha256(b).hexdigest()
    return b

m=json.loads(get('.zmetadata'))['metadata']
def decode(key):
    v=key.split('/')[0]
    s=m[v+'/.zarray']
    b=get(key)
    if b is None:
        return np.full(s['chunks'],np.nan)
    raw=np.frombuffer(get_codec(s['compressor']).decode(b),s['dtype']).reshape(s['chunks'])
    a=m[v+'/.zattrs']
    return np.where(raw==s['fill_value'],np.nan,raw.astype(float)*a.get('scale_factor',1)+a.get('add_offset',0))

x,y,z=[decode(k+'/0') for k in ['longitude','latitude','elevation']]
z=-z
dates=pd.to_datetime(np.r_[decode('time/0'),decode('time/1')][:m['time/.zarray']['shape'][0]],unit='h',origin='1950-01-01')
t=np.flatnonzero((dates>='2015-12-01')&(dates<'2025-12-01'))
assert len(t)==120 and np.isfinite(z).all()
q=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv')
def nearest(a,b):
    i=abs(a[:,None]-b.to_numpy()).argmin(0)
    assert np.max(abs(a[i]-b))<0.042
    return i
ix,iy=nearest(x,q.lon),nearest(y,q.lat)
print(z,dates[t[0]],dates[t[-1]],flush=True)
out={}
for var in ['mlotst','thetao']:
    shape=m[var+'/.zarray']['chunks']
    assert shape in ([68,2,64,64],[68,64,64])
    levels=[None] if var=='mlotst' else sorted(set(int(abs(z-h).argmin()) for h in [0,5,10,15,20,25,30,35,40]))
    items={}
    for k in levels:
        name='mld' if k is None else 't%.3f'%z[k]
        out[name]=np.full((120,len(q)),np.nan)
        for a in np.unique(t//68):
            for b,c in set(zip(iy//64,ix//64)):
                key=var+'/'+'.'.join(map(str,[a]+([] if k is None else [k//2])+[b,c]))
                items.setdefault(key,[]).append((name,k,np.where(t//68==a)[0],np.where((iy//64==b)&(ix//64==c))[0]))
    def take(key):
        w=decode(key)
        for name,k,rows,cols in items[key]:
            v=w if k is None else w[:,k%2]
            out[name][np.ix_(rows,cols)]=v[(t[rows]%68)[:,None],iy[cols]%64,ix[cols]%64]
    with ThreadPoolExecutor(7) as pool:
        list(pool.map(take,sorted(items)))
    print(var,[(k,np.isfinite(a).sum()) for k,a in out.items()],flush=True)
    json.dump(dict(base=base,files=audit),open('ocean_sources.json','w'),sort_keys=True,indent=1)
    np.savez_compressed(cache/'ocean.npz',months=dates[t].strftime('%Y-%m').to_numpy(dtype='U7'),x=x[ix],y=y[iy],**out)
