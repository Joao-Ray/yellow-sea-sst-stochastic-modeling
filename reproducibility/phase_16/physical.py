"""Exact profile screens. No extrapolation, input decimals treated literally."""
from pathlib import Path
from fractions import Fraction as F
import csv
import hashlib
from collections import defaultdict, Counter
root = Path(__file__).resolve().parent


def load(pattern, digest):
    path, = root.parent.glob(pattern)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open() as f:
        return list(csv.DictReader(f))


def excluded(x, t, limit):
    # x starts at 0. Check whether every interior interface exceeds limit
    # in the same signed direction. Multiply contrast by x(H-x).
    H = x[-1]
    I = [0]
    for i in range(len(x)-1):
        I.append(I[-1]+(x[i+1]-x[i])*(t[i]+t[i+1])/2)

    def positive(sign):
        for i, (l, r) in enumerate(zip(x, x[1:])):
            A = sign*H*(t[i+1]-t[i])/(2*(r-l)) + limit
            B = sign*(H*t[i]-I[-1])-limit*(H-2*l)
            C = sign*(H*I[i]-l*I[-1])-limit*l*(H-l)
            if 0 < l and C <= 0:
                return False
            if A > 0 and 0 < -B < 2*A*(r-l) and 4*A*C <= B*B:
                return False
            if A == B == C == 0:
                return False
        return True
    return positive(1) or positive(-1)


def row(key, values):
    z, t, s, d = zip(*sorted(values))
    x = [v-z[0] for v in z]
    assert all(a < b for a,b in zip(x,x[1:]))
    span = lambda u: max(u)-min(u)
    err = min(max(span(t[:i]),span(t[i:])) for i in range(1,len(t)))/2
    constrained = max(err,(span(t)-F('4.5'))/2)
    vals = (z[0], z[-1], t[0]-t[-1], s[-1]-s[0], d[-1]-d[0] if d[0] is not None else None, err, constrained)
    return [*key,len(z),*(round(float(v),6) if v is not None else '' for v in vals),
            *(int(excluded(x,t,F(k))) for k in ('4','4.5','5.5'))]


if __name__ == '__main__':
    assert excluded([F(0),F(1)],[F(0),F(10)],F(4))
    assert not excluded([F(0),F(1)],[F(0),F(10)],F(5))
    groups = defaultdict(list)
    for a in load('phase_07*/source_data/glorys_teos10_section.csv','430394cf3b5deddf96b782f13edc452555094389904f82fe80f5d5f807b94d59'):
        if a['sigma0_kg_m3']:
            groups['GLORYS',a['month'],float(a['lon']),float(a['lat']),'m'].append(
                tuple(F(a[k]) for k in ('depth_m','potential_temp_deg_c','practical_salinity','sigma0_kg_m3')))
    for a in load('phase_14*/observed.csv','7ffb891e43d5ca4804a19290c1f338582fbb54836e974cdb95bf5f8dd47894cd'):
        groups['Argo','2024-08-29',124.058,38.302,'dbar'].append((F(a['PRES']),F(a['TEMP']),F(a['PSAL']),None))
    rows = [row(k,v) for k,v in sorted(groups.items())]
    assert len(rows)==135
    with (root/'physical.csv').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('source,date,lon,lat,vertical_unit,n,first,last,top_minus_last_C,last_minus_top_SP,last_minus_top_sigma0,step_error_C,step_error_Z45_C,exclude_Z4,exclude_Z45,exclude_Z55'.split(','))
        w.writerows(rows)
    for m in sorted({v[1] for v in rows}):
        print(m,Counter(tuple(v[-3:]) for v in rows if v[1]==m))

    from scipy.io import netcdf_file
    import numpy as np
    with (root/'rawargo.csv').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['file','context','date','lon','lat','vertical_unit','n','first','last','top_minus_last_C','last_minus_top_SP','last_minus_top_sigma0','step_error_C','step_error_Z45_C','exclude_Z4','exclude_Z45','exclude_Z55'])
        for a in load('phase_08_seq*/results/argo_profile_audit.csv','dca8fee3041b0ae02cfe91d22d88c46975beb036f35d9adf64887f77c66f52e2'):
            p, = root.parent.glob('phase_08_seq*/source_data/argo/'+a['filename'])
            assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']
            with netcdf_file(p,mmap=False) as f:
                v=f.variables
                keys=['PRES','TEMP','PSAL']
                mask=np.logical_and.reduce([v[k+'_ADJUSTED_QC'].data[0]==b'1' for k in keys])
                assert mask.sum()==int(a['adjusted_qc1_levels'])
                vals=[(*map(F,xyz),None) for xyz in zip(*(v[k+'_ADJUSTED'].data[0,mask].astype(float) for k in keys))]
                key=(p.name,a['context_eligible'],a['time_utc'],a['longitude'],a['latitude'],'dbar')
                w.writerow(row(key,vals) if vals else [*key,0]+['']*10)
