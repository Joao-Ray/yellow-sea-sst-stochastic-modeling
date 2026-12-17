"""Native-grid physical constraints and same-support retrospective proxy reveals."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack
import xarray as xr

PHASE = Path(__file__).resolve().parents[1]
OLD = PHASE.parent/"phase_06a_figure_upgrade/source_data"
P7 = PHASE.parent/"phase_07_robust_identifiability/source_data"
P = json.loads((PHASE/"PROTOCOL.json").read_text())


def load_cube(region, year, coordinates):
    directory = PHASE/"source_data/noaa" if region == "yellow_bohai" else P7/"noaa_oisst_ncss"
    with xr.open_dataset(directory/f"{region}_{year}.nc") as ds:
        field = ds.sst.sel(lat=xr.DataArray(coordinates[:,0], dims="point"),
                           lon=xr.DataArray(coordinates[:,1], dims="point"))
        return pd.DatetimeIndex(field.time.to_numpy()), field.transpose("time", "point").to_numpy()


def edges_for(coords):
    as_int = np.rint(coords*8).astype(int)
    idx = {tuple(x): j for j,x in enumerate(as_int)}
    return np.array([(i, idx[y]) for i,(lat,lon) in enumerate(as_int)
                     for y in [(lat+2,lon),(lat,lon+2)] if y in idx], dtype=int)


def difference_matrix(edges, n):
    ix = np.arange(len(edges))
    return csr_matrix((np.tile([-1,1],len(ix)),(np.repeat(ix,2), edges.ravel())),shape=(len(ix),n))


def forecast_arrays():
    z = np.load(OLD/"archived_forecasts.npz")
    lon,lat = np.meshgrid(z["0_x"],z["0_y"])
    keep = np.logical_and.reduce([np.isfinite(z[f"{k}_value"]) for k in [0,1,2]])
    coords = np.column_stack((lat[keep],lon[keep]))
    assert len(coords) == 651
    e,g = z["1_value"][keep],z["2_value"][keep]
    assert np.allclose(e-z["0_value"][keep],z["4_value"][keep]) and np.allclose(g-z["0_value"][keep],z["5_value"][keep])
    weight = np.cos(np.deg2rad(coords[:,0])).astype(float)
    weight /= weight.sum()
    return coords,weight,e,g,z["0_value"][keep]


def physical(coords, edges):
    rows, day_rows = [], []
    stored = pd.read_csv(P7/"regional_cell_support.csv")
    shelf_cal = None
    for region in P["physical_test"]["regions"]:
        cur = coords if region == "yellow_bohai" else stored[stored.region.eq(region)][["latitude","longitude"]].to_numpy()
        edge = edges if region == "yellow_bohai" else edges_for(cur)
        delta = difference_matrix(edge,len(cur))
        arrays = {y:load_cube(region,y,cur) for y in P["physical_test"]["training_years"]+P["physical_test"]["test_years"]}
        if any(not np.isfinite(arr).all() for _,arr in arrays.values()):
            raise ValueError(f"Missing native raster values on frozen mask: {region}")
        trend = np.concatenate([arrays[y][1] for y in P["physical_test"]["training_years"]])
        trn_abs = np.abs(delta.dot(trend.T).T)
        cap = trn_abs.max(axis=0)
        envelopes = {"q99":np.quantile(trn_abs,.99,axis=0), "max":cap, "max_plus_point25":cap+.25}
        if region == "yellow_bohai":
            shelf_cal = envelopes["max_plus_point25"]
        degree = np.asarray(np.abs(delta).sum(axis=0)).ravel()
        for year in P["physical_test"]["test_years"]:
            t, x = arrays[year]
            diffs = delta.dot(x.T).T
            raw = np.diff(x,axis=0)
            lap = -delta.T.dot(diffs[:-1].T).T/np.maximum(degree,1)
            resid = raw - .12*lap
            for mode, env in envelopes.items():
                hits = np.abs(diffs) > env+1e-8
                for dt, n in zip(t,hits.sum(axis=1),strict=True):
                    day_rows.append((region,year,mode,dt.date(),len(edge),int(n)))
                for season, months in {"all":range(1,13),"DJF":[12,1,2],"JJA":[6,7,8]}.items():
                    m=np.isin(t.month, months)
                    d=np.isin(t[1:].month, months)
                    step = np.abs(raw[d])
                    innovation = np.abs(resid[d])
                    rows.append(dict(region=region,year=year,radius=mode,season=season,cells=len(cur),
                        edges=len(edge),days=int(m.sum()), edge_days=int(m.sum()*len(edge)),
                        violating_edge_days=int(hits[m].sum()), violating_days=int(hits[m].any(axis=1).sum()),
                        median_cap=float(np.median(env)),max_excess=float(np.maximum(np.abs(diffs[m])-env,0).max()),
                        persistence_daily_mae=float(step.mean()),diffusion_daily_mae=float(innovation.mean()),
                        paired_mae_difference=float(np.mean(innovation-step))))
    pd.DataFrame(rows).to_csv(PHASE/"results/physical_feasibility.csv",index=False)
    pd.DataFrame(day_rows,columns=["region","year","radius","date","edges","violations"]).to_csv(
        PHASE/"results/physical_daily.csv",index=False)
    pd.DataFrame({"i":edges[:,0],"j":edges[:,1],"max_plus_point25":shelf_cal}).to_csv(
        PHASE/"results/shelf_edges.csv",index=False)


def bound(q,c,lo,hi):
    return (c+np.minimum(q*lo,q*hi).sum(),c+np.maximum(q*lo,q*hi).sum())


def offset_bound(q,c,selected,readings):
    lo0,hi0=-3.,35.
    err=.25
    blo=max(-.5,np.max(readings-hi0-err,initial=-np.inf))
    bhi=min(+.5,np.min(readings-lo0+err,initial=np.inf))
    if blo>bhi:
        return np.nan,np.nan
    knots=np.r_[blo,bhi,np.clip(readings-lo0-err,blo,bhi),np.clip(readings-hi0+err,blo,bhi)]
    values=[]
    for b in np.unique(knots):
        lo=np.full(q.size,lo0)
        hi=np.full(q.size,hi0)
        lo[selected]=np.maximum(lo0,readings-b-err)
        hi[selected]=np.minimum(hi0,readings-b+err)
        values.append(bound(q,c,lo,hi))
    return min(v[0] for v in values),max(v[1] for v in values)


def preference(q, direction, guide, lo, hi):
    sign=np.where(q>=0,1,-1)*direction
    return np.abs(q)*np.where(sign>=0,guide-lo,hi-guide)


def uniform_order(coords):
    scale = np.cos(np.deg2rad(coords[:,0].mean()))
    xy = coords*np.array([1.,scale])
    seed = np.argmin(np.sum((xy-xy.mean(axis=0))**2,axis=1))
    sep=np.full(len(xy),np.inf)
    order=[]
    while len(order)<len(xy):
        order.append(seed)
        sep=np.minimum(sep, np.sum((xy-xy[seed])**2,axis=1))
        sep[order]=-1
        seed=int(np.argmax(sep))
    return np.asarray(order)


def proxy_replay(coords,weight,e,g,observed,edges):
    q=2*weight*(g-e)
    c=np.dot(weight,e*e-g*g)
    target=c+np.dot(q,observed)
    dated_t, dated_cube=load_cube("yellow_bohai", 2024, coords)
    provider=dated_cube[dated_t==pd.Timestamp("2024-08-15")][0]
    development=[load_cube("yellow_bohai", year, coords) for year in (2019,2020,2021)]
    prior_year=np.concatenate([v[t.month==8] for t,v in development])
    guide=prior_year.mean(axis=0)
    z=np.load(OLD/"matched_sst.npz")
    fields=[]
    for k in (0,1):
        x=xr.DataArray(z[f"{k}_value"],coords={"lat":z[f"{k}_y"],"lon":z[f"{k}_x"]},dims=("lat","lon"))
        fields.append(x.reindex(lat=np.unique(coords[:,0]),lon=np.unique(coords[:,1])).sel(
                        lat=xr.DataArray(coords[:,0],dims="point"),lon=xr.DataArray(coords[:,1],dims="point")).to_numpy())
    disagreement=np.abs(fields[0]-fields[1])
    has_proxy=np.isfinite(disagreement)
    disagreement=np.where(has_proxy,disagreement,0.)
    mat=difference_matrix(edges,len(q))
    a=vstack([mat,-mat]).tocsr()
    cap=pd.read_csv(PHASE/"results/shelf_edges.csv").max_plus_point25.to_numpy()
    rhs=np.r_[cap,cap]
    guide=np.clip(guide,-3,35)
    records, chosen = [], []
    orders={"uniform":uniform_order(coords),"proxy_disagreement":np.argsort(-disagreement,kind="stable"),
            "loss_leverage":np.argsort(-abs(q),kind="stable")}
    jobs=[("random",s,np.random.default_rng(s).permutation(len(q)))
          for s in P["proxy_replay"]["random_seeds"]]+[(k,-1,o) for k,o in orders.items()]
    jobs.extend((k,-1,None) for k in ("adaptive_directional","robust_directional","physical_directional"))
    epsilon=1e-9
    for method,seed,order in jobs:
        lower,upper,read=np.full(len(q),-3.),np.full(len(q),35.),[]
        available=np.ones(len(q),dtype=bool)
        first=None
        for used in range(max(P["proxy_replay"]["budgets"])+1):
            status="feasible"
            priority=None
            if method=="physical_directional":
                pair=[linprog(sign*q,A_ub=a,b_ub=rhs,bounds=list(zip(lower,upper)), method="highs") for sign in (1,-1)]
                if all(r.success for r in pair):
                    lo,hi=c+pair[0].fun,c-pair[1].fun
                    priority=np.abs(pair[0].x-pair[1].x)*(abs(q)+1e-10)
                elif all(r.status==2 for r in pair):
                    status,lo,hi="infeasible",np.nan,np.nan
                else:
                    raise RuntimeError([(r.status,r.message) for r in pair])
            elif method=="robust_directional":
                lo,hi=offset_bound(q,c,np.asarray(read,int),observed[read])
            else:
                lo,hi=bound(q,c,lower,upper)
            direction=1 if lo>epsilon else -1 if hi< -epsilon else 0
            if first is None and direction:
                first=used
            if used in P["proxy_replay"]["budgets"]:
                records.append(dict(method=method,seed=seed,observations=used,lower=lo,upper=hi,width=hi-lo,
                    label=direction,first_cost=first,feasibility=status,full_archive_target=target,
                    contains_target=bool(lo-epsilon<=target<=hi+epsilon)))
            if used==max(P["proxy_replay"]["budgets"]):
                continue
            if order is None:
                if priority is None:
                    midpoint=(lo+hi)/2
                    prefer=1 if midpoint>=0 or not np.isfinite(midpoint) else -1
                    priority=preference(q,prefer,guide,lower,upper)
                pick=int(np.argmax(np.where(available,priority,-np.inf)))
            else:
                pick=int(order[used])
            available[pick]=False
            read.append(pick)
            lower[pick]=upper[pick]=observed[pick]
            chosen.append(dict(method=method,seed=seed,cost=used+1,cell=pick))
    pd.DataFrame(records).to_csv(PHASE/"results/proxy_budget_paths.csv",index=False)
    pd.DataFrame(chosen).to_csv(PHASE/"results/proxy_acquisitions.csv",index=False)
    pd.DataFrame(dict(latitude=coords[:,0],longitude=coords[:,1],weight=weight,EOF_AR=e,ExtraTrees=g,
                      archived_OISST=observed,NOAA_PSL_OISST=provider,august_development=guide,
                      climatological_proxy_gap=np.where(has_proxy,disagreement,np.nan))).to_csv(
        PHASE/"source_data/proxy_case.csv",index=False)
    actual_edge=np.abs(mat.dot(observed))
    meta=dict(score=target,PSL_score=c+np.dot(q,provider),
              product_version_max_cell_difference=float(np.max(np.abs(provider-observed))),
              cap_violating_edges=int(np.sum(actual_edge>cap+1e-8)),edges=len(edges),
              proxy_climatology_cells=int(has_proxy.sum()))
    (PHASE/"results/proxy_case.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(meta)


if __name__ == "__main__":
    coords,w,e,g,y=forecast_arrays()
    edges=edges_for(coords)
    physical(coords,edges)
    proxy_replay(coords,w,e,g,y,edges)
