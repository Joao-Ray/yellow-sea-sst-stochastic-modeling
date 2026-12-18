"""Symmetric decomposition of TEOS-10 endpoint density differences; descriptive."""
from pathlib import Path
import gsw,numpy as np,csv
f,=Path('..').glob('phase_07*/source_data/glorys_teos10_section.csv')
d=np.genfromtxt(f,delimiter=',',dtype=None,names=True,encoding='utf8')
d=d[np.isfinite(d['sigma0_kg_m3'])]
def density(sa,pt):return gsw.sigma0(sa,gsw.CT_from_pt(sa,pt))
with open('density.csv','w') as fp:
    writer=csv.writer(fp)
    writer.writerow(['month','lon','max_depth_m','thermal_kg_m3','saline_kg_m3','density_kg_m3','first_interval_midpoint_above_0.03_m','east_surface_slope_C_km','east_20m_slope_C_km'])
    for month in np.unique(d['month']):
        w=d[d['month']==month]
        rows=[]
        for lon in sorted(set(w['lon'])):
            s=np.sort(w[w['lon']==lon],order='depth_m')
            h=s['depth_m']
            sa=gsw.SA_from_SP(s['practical_salinity'],gsw.p_from_z(-h,s['lat']),lon,s['lat'])
            pt=s['potential_temp_deg_c']
            rho=density(sa,pt)
            assert max(abs(rho-s['sigma0_kg_m3']))<1e-6 and h[-1]>=20
            delta=rho[-1]-rho[0]
            thermal=.5*(density(sa[0],pt[-1])-rho[0]+rho[-1]-density(sa[-1],pt[0]))
            idx=np.flatnonzero(rho-rho[0]>.03)
            mid=(h[idx[0]]+h[idx[0]-1])/2 if idx.size else np.nan
            rows.append([lon,h[-1],thermal,delta-thermal,delta,mid,pt[0],np.interp(20,h,pt)])
        x=np.array(rows)
        assert x.shape==(67,8)
        slope=np.diff(x[:,6:],axis=0)/(111.195*np.cos(np.deg2rad(35.5))*np.diff(x[:,:1],axis=0))
        for row,gradient in zip(x,np.vstack((slope,[np.nan,np.nan]))):
            writer.writerow([month,*[round(v,8) for v in [*row[:6],*gradient]]])
        print(month,'medians thermal, saline, total',np.median(x[:,2:5],axis=0),
              'thermal <0 and total >0',sum((x[:,2]<0)&(x[:,4]>0)),
              'density threshold found',sum(np.isfinite(x[:,5])),
              'median depth if found',np.nanmedian(x[:,5]),
              'median and max abs horizontal slope (top,20m)',np.median(abs(slope),axis=0),abs(slope).max(axis=0))
