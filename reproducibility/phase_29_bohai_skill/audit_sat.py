"""Independent sensor-family sensitivity using only SLSTR codes in CMEMS L3S."""
import json,sys,subprocess,hashlib,itertools
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from numcodecs import get_codec
import numpy as np
import pandas as pd
cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
base='https://s3.waw3-1.cloudferro.com/mdl-arco-geo-045/arco/SST_GLO_PHY_L3S_MY_010_039/cmems_obs-sst_glo_phy_my_l3s_P1D-m_202311/geoChunked.zarr/'
log={}
def get(k):
    f=cache/k.replace('/','_')
    if not f.exists():
        r=subprocess.run(['curl','-fsSL','--max-time','90','--retry','2',base+k],capture_output=True)
        if r.returncode and b'403' in r.stderr and k.split('/')[0] in ['sources_of_sst','quality_level','sea_surface_temperature']:
            log[k]='HTTP 403, excluded'
            return None
        r.check_returncode()
        val=r.stdout
        f.write_bytes(val)
    raw=f.read_bytes()
    log[k]=hashlib.sha256(raw).hexdigest()
    return raw
m=json.loads(get('.zmetadata'))['metadata']
def array(v,key):
    s=m[v+'/.zarray']
    buf=get(v+'/'+key)
    if buf is None:return np.full(s['chunks'],np.nan)
    raw=get_codec(s['compressor']).decode(buf)
    return np.frombuffer(raw,dtype=s['dtype']).reshape(s['chunks'])
time=np.r_[array('time','0'),array('time','1')][:m['time/.zarray']['shape'][0]]
dt=pd.to_datetime(time,unit='s',origin='1981-01-01').normalize()
print(dt[0],dt[-1],flush=True)
x=array('longitude','0');y=array('latitude','0')
ix=np.where((x>117.4)&(x<121.4))[0];iy=np.where((y>37.4)&(y<40.6))[0]
it=np.where((dt.year>=2026)&(dt.year<=2026)&dt.month.isin([3,4,5]))[0]
ids=[it,iy,ix]
chunks=[2112,16,32]
def subset(v):
    out=np.full((len(it),len(iy),len(ix)),np.nan)
    def take(key):
        b=array(v,'.'.join(map(str,key)))
        sl=[np.where(w//n==k)[0] for w,n,k in zip(ids,chunks,key)]
        inn=[w[s]%n for w,s,n in zip(ids,sl,chunks)]
        out[np.ix_(*sl)]=b[np.ix_(*inn)]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(take,itertools.product(*[np.unique(w//n) for w,n in zip(ids,chunks)])))
    return out
v=subset('sea_surface_temperature')*.01
quality=subset('quality_level')
src=subset('sources_of_sst')
assert m['sources_of_sst/.zattrs']['flag_meanings'].split()[15:17]==['SLSTR_SENTINEL3A','SLSTR_SENTINEL3B']
g=pd.read_csv('../phase_26_sst_validation/analysis/geography.csv').query('region==0')
rows=[];allrows=[];tags=[]
for j,r in g.iterrows():
    u,w=np.where((np.floor(y[iy,None]*4+1e-7)==int(r.lat*4))&(np.floor(x[ix]*4+1e-7)==int(r.lon*4)))
    a=v[:,u,w];s=src[:,u,w]
    valid=(quality[:,u,w]==5)&np.isfinite(s)&(a>=-2)&(a<=35)
    for i in np.flatnonzero(valid.sum(1)>0):
        allrows.append([dt[it[i]],j,valid[i].sum(),a[i,valid[i]].mean()])
        if valid[i].sum()>=5:tags.append([dt[it[i]],j,valid[i].sum(),a[i,valid[i]].mean(),"|".join(str(int(code)) for code in s[i,valid[i]])])
    ok=(quality[:,u,w]==5)&np.isin(s,[16,17])&(a>=-2)&(a<=35)
    for i in np.flatnonzero(ok.sum(1)>0):
        rows.append([dt[it[i]],j,ok[i].sum(),a[i,ok[i]].mean()])
pd.DataFrame(allrows,columns=['date','cell','pixels','sst']).to_csv(cache/'multi.csv',index=False,float_format='%.7g')
pd.DataFrame(rows,columns=['date','cell','pixels','sst']).to_csv(cache/'slstr.csv',index=False,float_format='%.7g')
json.dump(dict(base=base,sha256=log),open('audit_sources.json','w'),indent=1,sort_keys=True)
print(len(rows))
pd.DataFrame(tags,columns=['date','cell','pixels','sst','sources']).to_csv(cache/'tags.csv',index=False,float_format='%.7g')
