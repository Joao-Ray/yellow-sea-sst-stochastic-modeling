"""Audit public Argo records and check actual archive-provider access."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import shutil

import gsw
import numpy as np
import pandas as pd
import requests
import xarray as xr

PHASE=Path(__file__).resolve().parents[1]
SOURCE=PHASE.parent/"phase_06a_figure_upgrade/source_data/argo_context.csv"
RETRIEVAL=PHASE.parent/"phase_07_robust_identifiability/scripts/probe_sources.py"
spec=importlib.util.spec_from_file_location("phase7_probes",RETRIEVAL)
provider=importlib.util.module_from_spec(spec)
spec.loader.exec_module(provider)


def inspect(cache):
    table=pd.read_csv(SOURCE, dtype={"platform":str})
    published=PHASE/"source_data/argo"
    published.mkdir(parents=True,exist_ok=True)
    rows=[]
    for r in table.itertuples():
        target=published/r.url.rsplit("/",1)[-1]
        local=cache/target.name
        row=dict(filename=target.name,source=r.url,sha256=r.original_sha256,context_eligible=r.plotted,
                 use_in_products="unresolved")
        if not target.exists():
            if local.exists() and sha256(local.read_bytes()).hexdigest()==r.original_sha256:
                shutil.copyfile(local,target)
            else:
                response=requests.get(r.url,timeout=20)
                if response.ok and sha256(response.content).hexdigest()==r.original_sha256:
                    target.write_bytes(response.content)
                else:
                    rows.append({**row,"status":f"download_or_version_{response.status_code}"})
                    continue
        if sha256(target.read_bytes()).hexdigest()!=r.original_sha256:
            raise ValueError(target)
        with xr.open_dataset(target) as ds:
            a=lambda x:np.asarray(ds[x]).ravel()
            text=lambda x:a(x)[0].decode().strip()
            t=pd.Timestamp(a("JULD")[0]); lat=float(a("LATITUDE")[0]);lon=float(a("LONGITUDE")[0])
            p,v,s=[a(k+"_ADJUSTED") for k in ("PRES","TEMP","PSAL")]
            mask=np.isfinite(p)&np.isfinite(v)&np.isfinite(s)
            for k in ("PRES","TEMP","PSAL"):
                mask &= a(k+"_ADJUSTED_QC")==b"1"
            qc_position=text("POSITION_QC"); qc_time=text("JULD_QC")
            density=gsw.sigma0(gsw.SA_from_SP(s,p,lon,lat),gsw.CT_from_t(gsw.SA_from_SP(s,p,lon,lat),v,p))
            surf=mask&(p>=2)&(p<=15)
            deep=mask&(p>=25)&(p<=45)
            inside=33.2<=lat<=40.7 and 117.2<=lon<=126.4
            valid=bool(qc_position=="1" and qc_time=="1" and surf.any() and deep.any())
            err=a("TEMP_ADJUSTED_ERROR")
            row.update(status="read",platform=text("PLATFORM_NUMBER"),provider_mode=text("DATA_MODE"),
              WMO_instrument_type=text("WMO_INST_TYPE"),time_utc=t.isoformat(),latitude=lat,longitude=lon,
              position_qc=qc_position,time_qc=qc_time,within_shelf_bounds=inside,
              season="DJF" if t.month in (12,1,2) else "JJA" if t.month in (6,7,8) else "other",
              adjusted_qc1_levels=int(mask.sum()),depth_min_dbar=float(p[mask].min()) if mask.any() else np.nan,
              shallow_n=int(surf.sum()), deep_n=int(deep.sum()),
              max_provider_adjusted_temperature_error_C=np.nanmax(err[mask]) if mask.any() else np.nan,
              shallow_minus_deep_C=float(v[surf].mean()-v[deep].mean()) if valid else np.nan,
              deep_minus_shallow_sigma0=float(density[deep].mean()-density[surf].mean()) if valid else np.nan)
        rows.append(row)
    return pd.DataFrame(rows)


def probe(cache):
    cache.mkdir(parents=True,exist_ok=True)
    targets={**provider.URLS,
             "NOAA_OISST":"https://www.ncei.noaa.gov/products/optimum-interpolation-sst",
             "NOAA_iQuam_official_months":"https://www.star.nesdis.noaa.gov/pub/socd/sst/iquam/v2.10/?C=D%3BO%3DA"}
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows=list(pool.map(lambda item:provider.capture(item,cache),targets.items()))
    (PHASE/"logs/observational_source_probes.json").write_text(json.dumps(rows,indent=2)+"\n")
    print([(r["item"],r["status"]) for r in rows])


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--argo-cache",type=Path,required=True)
    cli.add_argument("--probe-cache",type=Path,required=True)
    args=cli.parse_args()
    data=inspect(args.argo_cache)
    data.to_csv(PHASE/"results/argo_profile_audit.csv",index=False)
    if "shallow_minus_deep_C" in data:
        d=data.query("within_shelf_bounds == True").dropna(subset=["shallow_minus_deep_C"])
        print(d.groupby("season").agg(profiles=("filename","size"),platforms=("platform","nunique"),
              delta_C_median=("shallow_minus_deep_C","median"),sigma0_median=("deep_minus_shallow_sigma0","median")))
    probe(args.probe_cache)
