"""HYCOM snapshots with time-limited instrument access and a paired calibration."""
from sparse import root,load,dates
from scipy.spatial.distance import cdist
from scipy.stats import norm
import netCDF4 as nc
import numpy as np
import pandas as pd

def read(area,m,v,d):
    fields={}
    for k in range(1,32,7):
        name=f'{area}_{m}_{v}_{d}_{k}.nc'
        if (area,m,v,d)==('Shelf','08','water_temp',0): name=f'sst{k}.nc'
        p=root/'ocean10'/name
        if not p.exists(): p=root/"ocean10"/f"{area}_{m}_{v}_{d}.nc"
        if not p.exists(): continue
        with nc.Dataset(p) as f:
            assert abs(float(f["depth"][0])-d)<.01
            assert f[v].units=={'water_temp':'degC','water_u':'m/s','water_v':'m/s'}.get(v,f[v].units)
            lat=f['lat'][:].data
            lon=f['lon'][:].data%360
            for t,dt in enumerate(nc.num2date(f['time'][:],f['time'].units)):
                assert dt.hour==0
                fields[pd.Timestamp(str(dt))]=(lat,lon,f[v][t,0].filled(np.nan))
    return fields

def experiment(area,month):
    O,x,y,a,b,w=load(area)
    raw=[read(area,month,v,d) for v,d in [('water_temp',0),('water_u',0),('water_v',0),('water_temp',10),('salinity',0)]]
    days=sorted(raw[0])
    if not days:return []
    assert all((r-l).days==1 for l,r in zip(days,days[1:]))
    lat,lon,_=raw[0][days[0]]
    X,Y=np.meshgrid(lon,lat)
    data=[]
    for var in raw:
        values=[]
        for day in days:
            if day not in var:
                values.append(np.full_like(X,np.nan));continue
            ly,lx,m=var[day]
            assert np.allclose(lat,ly) and np.allclose(lon,lx)
            values.append(m)
        data.append(np.stack(values))
    T,U,V,sub,S=data
    valid=np.isfinite(T).all(0)
    km=111.2*np.cos(np.deg2rad(y.mean()))
    locations=np.c_[x*km,y*111.2]
    native=np.c_[X[valid]*km,Y[valid]*111.2]
    distances=cdist(locations,native)
    keep=distances.min(1)<=10
    pick=distances[keep].argmin(1)
    points=locations[keep]
    w=w[keep]/w[keep].sum()
    local=cdist(points,points)
    target=T[:,valid][:,pick]
    assert ((target>=-3)&(target<=35)).all()
    date_idx=dates.get_indexer(days)
    assert (date_idx>=0).all()
    a,b=[v[date_idx][:,keep] for v in (a,b)]
    q=-2*(a-b)*w
    c=((a-b)*(a+b)*w).sum(1)
    rng=np.random.default_rng(10668)
    rows=[]; paths=[]
    # Virtual instrument costs and errors in the same order as below.
    sd=np.array([.12,.17,.25,.1,.18,.14])
    fee=np.array([1,2,2,4,5,3])
    lag=np.array([2,6,5,16,36,3])
    radius=norm.isf(.05/(2*6*len(days)))*np.hypot(sd,.08)
    for rep in range(32):
        tape=rng.normal(size=(len(days),6))*sd
        fail=rng.random(tape.shape)<.08
        cal=rng.normal(0,.08,len(days))
        bias=rng.normal(0,.4,len(days))
        for strategy in ('random','target'):
            mobile=drifter=len(points)//2
            for t,day in enumerate(days):
                drift=np.array([u[t][valid][pick[drifter]] for u in (U,V)])
                if t and np.isfinite(last).all():
                    drifter=np.argmin(np.linalg.norm(points-(points[drifter]+last*86.4),axis=1))
                last=np.array([u[t][valid][pick[drifter]] for u in (U,V)])
                reach=np.flatnonzero(local[mobile]<=35)
                mobile=rng.choice(reach) if strategy=='random' else reach[np.argmax(abs(q[t,reach]))]
                ids=[0,drifter,len(points)//2,len(points)//3,t%len(points),mobile]
                L=np.full(len(points),-3.); H=np.full(len(points),35.)
                charged=1; accepted=0; profile=np.nan; footprint=np.nan
                for j,i in enumerate(ids):
                    if j==3 and t%10:continue
                    if j==1 and not np.isfinite(last).all():continue
                    charged+=fee[j]
                    if fail[t,j]:continue
                    value=target[t,i]+bias[t]+tape[t,j]
                    if j==3:profile=sub[t][valid][pick[i]]+bias[t]+tape[t,j]
                    if j==2:
                        mask=local[i]<=32
                        value=target[t,mask].mean()+bias[t]+tape[t,j]
                        footprint=value-bias[t]-cal[t]
                        continue
                    if lag[j]>24:continue
                    value-=bias[t]+cal[t]
                    L[i]=max(L[i],value-radius[j]); H[i]=min(H[i],value+radius[j])
                    accepted+=1
                if np.isfinite(footprint):
                    # Necessary marginal bounds from the footprint sum, a conservative relaxation.
                    low=mask.sum()*(footprint-radius[2])-H[mask].sum()+H[mask]
                    high=mask.sum()*(footprint+radius[2])-L[mask].sum()+L[mask]
                    L[mask]=np.maximum(L[mask],low);H[mask]=np.minimum(H[mask],high)
                    accepted+=1
                lo=c[t]+np.minimum(q[t]*L,q[t]*H).sum()
                hi=c[t]+np.maximum(q[t]*L,q[t]*H).sum()
                D=c[t]+q[t]@target[t]
                invalid=(L>H).any()
                sign=0 if invalid else int(lo>.10)-int(hi<-.10)
                rows.append([area,day,rep,strategy,len(w),charged,accepted,D,hi-lo,int(sign*D>.1),int(sign!=0 and sign*D<=.1),sign==0,not invalid and lo<=D<=hi,np.isfinite(profile)])
                if rep==0 and strategy=='target':paths.append([mobile,drifter])
    np.savez_compressed(f'source_data/{area}_{month}.npz',X=X,Y=Y,T=T,U=U,V=V,sub=sub,S=S,x=x[keep],y=y[keep],q=q,path=paths,gap=a-b)
    return rows
rows=[]
for r in ('Shelf','NorthSeaWide'):
    for m in ('08','02'):rows.extend(experiment(r,m))
df=pd.DataFrame(rows,columns='area day rep rule cells cost received D width correct wrong abstain covered profile'.split())
df['month']=df.day.dt.month
df.groupby(['area','month','rule']).agg(days=('day','nunique'),paths=('rep','nunique'),cells=('cells','first'),cost=('cost','mean'),received=('received','mean'),width=('width','mean'),correct=('correct','mean'),wrong=('wrong','mean'),abstain=('abstain','mean'),covered=('covered','mean'),profiles=('profile','sum')).to_csv('results/ocean.csv')
df.groupby(['area','day','rule']).mean(numeric_only=True).to_csv('results/ocean_daily.csv')
