"""Add real GLORYS salinity and TEOS-10 stratification to the Phase 6A section."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import gsw
import numpy as np
import pandas as pd
from numcodecs import get_codec

PHASE = Path(__file__).resolve().parents[1]
SOURCE = PHASE.parent/"phase_06a_figure_upgrade"/"source_data"


def acquire(cache):
    cache.mkdir(parents=True,exist_ok=True)
    inherited = json.loads((SOURCE/"glorys_section_provenance.json").read_text())
    root = inherited["source"]
    manifest = {}

    def fetch(key):
        path = cache/key.replace("/","_")
        if not path.exists():
            temp=path.with_name(path.name+".partial")
            subprocess.run(["curl","-fsSL","--max-time","30","--retry","1",
                            f"{root}/{key}","-o",temp],check=True)
            temp.replace(path)
        content=path.read_bytes()
        manifest[key]=dict(url=f"{root}/{key}",bytes=len(content),sha256=sha256(content).hexdigest())
        if key in inherited["chunks"] and manifest[key]["sha256"] != inherited["chunks"][key]["sha256"]:
            raise ValueError(f"Coordinate/provider version changed for {key}")
        return content

    meta=json.loads(fetch(".zmetadata"))["metadata"]

    def decode(var,key):
        info=meta[var+"/.zarray"]
        raw=get_codec(info["compressor"]).decode(fetch(f"{var}/{key}"))
        return np.frombuffer(raw,dtype=info["dtype"]).reshape(info["chunks"])

    T=pd.read_csv(SOURCE/"glorys_section.csv")
    lon,lat,depth=(decode(var,"0") for var in ["longitude","latitude","elevation"])
    depth=-depth
    time=np.concatenate([decode("time","0"),decode("time","1")])[:meta["time/.zarray"]["shape"][0]]
    months=pd.to_datetime(time,origin="1950-01-01",unit="h").strftime("%Y-%m")
    info=meta["so/.zarray"]
    nt,nz,ny,nx=info["chunks"]
    ix={float(v):int(np.argmin(abs(lon-v))) for v in T.lon.unique()}
    iz={float(v):int(np.argmin(abs(depth-v))) for v in T.depth_m.unique()}
    iy=int(np.argmin(abs(lat-T.lat.iloc[0])))
    it={m:int(np.flatnonzero(months==m).item()) for m in T.month.unique()}
    keys=sorted({(t//nt,z//nz,iy//ny,x//nx) for t in it.values() for z in iz.values() for x in ix.values()})
    with ThreadPoolExecutor(max_workers=4) as ex:
        chunks=dict(zip(keys,ex.map(lambda k:decode("so",".".join(map(str,k))),keys)))
    attrs=meta["so/.zattrs"]
    sal=[]
    for r in T.itertuples():
        t,z,x=it[r.month],iz[r.depth_m],ix[r.lon]
        raw=chunks[t//nt,z//nz,iy//ny,x//nx][t%nt,z%nz,iy%ny,x%nx]
        sal.append(np.nan if raw==info["fill_value"] else raw*attrs["scale_factor"]+attrs["add_offset"])
    T["practical_salinity"]=sal
    valid=np.isfinite(T.potential_temp_deg_c) & np.isfinite(T.practical_salinity)
    p=gsw.p_from_z(-T.depth_m,T.lat)
    SA=gsw.SA_from_SP(T.practical_salinity,p,T.lon,T.lat)
    CT=gsw.CT_from_pt(SA,T.potential_temp_deg_c)
    T["sigma0_kg_m3"]=np.where(valid,gsw.sigma0(SA,CT),np.nan)
    if not (T.practical_salinity[valid].between(5,40).all() and valid.sum()>2000):
        raise ValueError("Invalid salinity decoding or inadequate support")
    T.to_csv(PHASE/"source_data/glorys_teos10_section.csv",index=False)
    (PHASE/"source_data/GLORYS_SALINITY_INPUTS.json").write_text(
        json.dumps({"providers":manifest,"temperature_source":"../phase_06a_figure_upgrade/source_data/glorys_section.csv",
                    "TEOS10_package_version":gsw.__version__},sort_keys=True,indent=2)+"\n")
    subset=T.loc[np.isclose(T.lon,123)&T.depth_m.between(0,30)].sort_values("depth_m")
    for month,a in subset.groupby("month"):
        print(month,"surface and ~29 m sigma0",a.sigma0_kg_m3.iloc[[0,-1]].to_list())
    print(T.groupby("month").sigma0_kg_m3.agg(["count","min","max"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    acquire(parser.parse_args().cache)
