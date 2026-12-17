"""Post-review cutoff sensitivity for the product-gap policy."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd
import xarray as xr

from shelf_analysis import bound, load_cube

PHASE=Path(__file__).resolve().parents[1]
DATE="2024-07-15"
URL=f"https://data.remss.com/amsr2/ocean/L3/v08.2/daily/2024/RSS_AMSR2_ocean_L3_daily_{DATE}_v08.2.nc"


def main(raw):
    if not raw.exists():
        urlretrieve(URL,raw)
    digest=hashlib.sha256(raw.read_bytes()).hexdigest()
    receipt=PHASE/"source_data/PRIOR_RSS_INPUT.json"
    if receipt.exists() and digest!=json.loads(receipt.read_text())["sha256"]:
        raise ValueError("RSS bytes differ from the archived cutoff scene")
    p=pd.read_csv(PHASE/"source_data/proxy_case.csv")
    coords=p[["latitude","longitude"]].to_numpy()
    time, cube=load_cube("yellow_bohai",2024,coords)
    y0=cube[time==pd.Timestamp(DATE)][0]
    with xr.open_dataset(raw,decode_times=False) as d:
        r=d.sel(lat=xr.DataArray(coords[:,0],dims="point"),
                lon=xr.DataArray(coords[:,1],dims="point"),**{"pass":2})
        s=r.SST.to_numpy()
        t=r.time.to_numpy()
        valid=np.isfinite(s)&(s>=-3)&(s<=35)&(t>=0)&(t<24)
        for flag in ("land_mask","sea_ice_mask","noobs_mask","coast_mask"):
            valid &= r[flag].to_numpy()==0
    key=np.where(valid,abs(s-y0),0.) if valid.sum()>=20 else np.zeros(len(s))
    order=np.argsort(-key,kind="stable")
    w,e,g=[p[k].to_numpy() for k in ["weight","EOF_AR","ExtraTrees"]]
    q,c=2*w*(g-e),np.dot(w,e*e-g*g)
    rows=[]
    for n in [0,8,16,32,49,64,96]:
        lo,hi=np.full(len(s),-3.),np.full(len(s),35.)
        take=order[:n]
        lo[take]=hi[take]=p.archived_OISST.iloc[take]
        a,b=bound(q,c,lo,hi)
        rows.append(dict(observations=n,lower=a,upper=b,width=b-a))
    out=pd.DataFrame(rows)
    out.to_csv(PHASE/"results/cutoff_proxy_sensitivity.csv",index=False)
    pd.DataFrame(dict(latitude=coords[:,0],longitude=coords[:,1],
        OISST=y0,AMSR2=np.where(valid,s,np.nan),AMSR2_utc_hours=np.where(valid,t,np.nan),
        accepted=valid,priority=key)).to_csv(PHASE/"source_data/prior_date_proxy.csv",index=False)
    meta=dict(scene_date=DATE,verification_date="2024-08-15",url=URL,sha256=digest,
              audited_valid_cells=int(valid.sum()),fallback=(int(valid.sum())<20),
              first_available_release_record="unknown",
              criterion="Fixed month-before scene; validate descending pass and four flags, SST and UTC limits")
    receipt.write_text(json.dumps(meta,indent=2)+"\n")
    print(meta)
    print(out.query("observations==49").to_string(index=False))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("raw",type=Path)
    main(cli.parse_args().raw)
