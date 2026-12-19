"""Historical Yellow Sea screens. Run offline. Inputs are frozen, see README."""
import csv
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
from scipy.io import netcdf_file

ROOT = Path(__file__).resolve().parent


def checked(name, digest):
    p = ROOT / name
    assert hashlib.sha256(p.read_bytes()).hexdigest() == digest
    return p


def save(name, rows):
    with (ROOT / name).open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def minimum(x, y):
    # Convex envelope of four affine functions on [0,1].
    lines = [(s*t, -s*u) for t,u in zip(y,x) for s in (-1,1)]
    knots = [0.,1.]
    for a,b in lines:
        for c,d in lines:
            if b != d and 0 < (c-a)/(b-d) < 1:
                knots.append((c-a)/(b-d))
    return min(max(abs(y-r*x)) for r in knots)


def bracket(x,y,e):
    lo,hi = 0.,1.
    for a,b in zip(x,y):
        if a == 0:
            if abs(b) > e:
                return None,None
        else:
            u,v = sorted(((b-e)/a,(b+e)/a))
            lo,hi = max(lo,u),min(hi,v)
    return (lo,hi) if lo <= hi else (None,None)


def contrasts(p, z, edges):
    if not len(p) or p[0] > edges[0] or p[-1] < edges[-1]:
        return None
    means = []
    for l,r in zip(edges,edges[1:]):
        t = np.r_[l,p[(p>l)&(p<r)],r]
        y = np.interp(t,p,z)
        means.append(np.sum(np.diff(t)*(y[:-1]+y[1:]))/(2*(r-l)))
    return means[0]-means[1]


def casts():
    p = checked('6990659_prof.nc','ebc04efaaffc486c1476457a2d3eb3ef7f7d939bc813d42080d90fe7eb35ea95')
    rows = []
    with netcdf_file(p,mmap=False) as f:
        v = f.variables
        for i,j in enumerate(v['JULD'][:]):
            good = v['POSITION_QC'][i]==v['JULD_QC'][i]==b'1'
            assert v['DATA_MODE'][i]==b'D'
            names = ['PRES_ADJUSTED','TEMP_ADJUSTED','PSAL_ADJUSTED']
            m = np.logical_and.reduce([v[k+'_QC'][i]==b'1' for k in names])
            p,t,s = [v[k][i,m].astype(float) for k in names]
            assert np.all(np.diff(p)>0)
            row = dict(position_qc=v['POSITION_QC'][i].decode(),time_qc=v['JULD_QC'][i].decode(),cycle=int(v['CYCLE_NUMBER'][i]),
                       utc=(datetime(1950,1,1)+timedelta(days=float(j))).isoformat(timespec='seconds'),
                       lon=float(v['LONGITUDE'][i]), lat=float(v['LATITUDE'][i]), levels=len(p),
                       max_gap_dbar=np.max(np.diff(p)) if len(p)>1 else None)
            for depth in [40,50,60]:
                for k,z in [('T',t),('S',s)]:
                    row[k+str(depth)] = contrasts(p,z,(8,20,depth)) if good else None
            rows.append(row)
    return rows


def pairs(rows):
    results = []
    for depth in [40,50,60]:
        for a,b in zip(rows,rows[1:]):
            lat,lon = np.radians([[a['lat'],b['lat']],[a['lon'],b['lon']]])
            h = np.sin(np.diff(lat)[0]/2)**2+np.prod(np.cos(lat))*np.sin(np.diff(lon)[0]/2)**2
            km = 12742*np.arcsin(np.sqrt(h))
            item = dict(bottom_dbar=depth,start=a['cycle'],end=b['cycle'],km=km if a['position_qc']==b['position_qc']=='1' else None,
                        epsilon_min=None,lo_1=None,hi_1=None,lo_2=None,hi_2=None)
            if a['T'+str(depth)] is not None and b['T'+str(depth)] is not None:
                x,y = [np.array([r['T'+str(depth)],10*r['S'+str(depth)]]) for r in (a,b)]
                item['epsilon_min'] = minimum(x,y)
                for e in [1,2]:
                    item['lo_'+str(e)],item['hi_'+str(e)] = bracket(x,y,e)
                    assert (item['lo_'+str(e)] is not None)==(item['epsilon_min']<=e)
            results.append(item)
    return results


def advection():
    p = checked('../../phase_16/glorys_shelf_2024.npz','30186693cd94a66912dbdfe2d76f5cdf6327be43d1c201a4cf03bd4c5c97e2ee')
    a = np.load(p)
    x,y = np.meshgrid(a['x'].astype(float),a['y'].astype(float))
    t = a['sst'][7].astype(float)
    # Central surface gradients. Restrict selection after computing stencil.
    dy,dx = np.gradient(t,np.radians(y[:,0]),np.radians(x[0,:]))
    adv = (dx*a['uo']/np.cos(np.radians(y))+dy*a['vo'])/6371000
    flux = adv*a['mlotst']*1025*3990
    out = []
    for i,j in zip(*np.where((x>=122)&(x<=126)&(y>=33)&(y<=39))):
        out.append(dict(lon=x[i,j],lat=y[i,j],top_C=t[i,j],lower_C=a['thetao'][i,j],
                        mld_m=a['mlotst'][i,j],adv_K_day=86400*adv[i,j],equiv_W_m2=flux[i,j]))
    return out


if __name__ == '__main__':
    assert minimum(np.array([1,-2]),np.array([.5,-1]))==0
    assert minimum(np.array([1,1]),np.array([1,-1]))==1
    assert bracket([0,0],[1,0],.5)==(None,None)
    c = casts()
    save('casts.csv',c)
    data = pairs(c)
    save('pairs.csv',data)
    for depth in [40,50,60]:
        val = [r for r in data if r['bottom_dbar']==depth and r['epsilon_min'] is not None]
        print(depth,len(val),np.median([r['epsilon_min'] for r in val]),
              np.median([r['km'] for r in val]),sum(r['km']<=5 for r in val),
              [sum(r['lo_'+str(e)] is None for r in val) for e in [1,2]])
    dense = {r["cycle"] for r in c if r["max_gap_dbar"] is not None and r["max_gap_dbar"]<=5}
    sub = [r for r in data if r["bottom_dbar"]==40 and r["epsilon_min"] is not None and r["start"] in dense and r["end"] in dense]
    print("max gap 5 dbar",len(sub),sum(r["epsilon_min"]>1 for r in sub),sum(r["epsilon_min"]>2 for r in sub))
    grid = advection()
    save('advection.csv',grid)
    f = np.array([r['equiv_W_m2'] for r in grid])
    print('cells, valid, |flux| quantiles',len(f),np.isfinite(f).sum(),
          np.nanpercentile(abs(f),[50,90,99]))
