"""Offline acceptance checks. This script never calls the live issue entry point."""
import argparse
import datetime as dt
from hashlib import sha256
import importlib.util
import io
import json
from pathlib import Path
import subprocess

import netCDF4 as nc
import numpy as np
import pandas as pd

PHASE=Path(__file__).resolve().parents[1]
ASSETS=PHASE/"source_data/rehearsal"
PARENT=PHASE.parent/"phase_03_empirical/scripts/prospective.py"
spec=importlib.util.spec_from_file_location("frozen_prospective_operator",PARENT)
operator=importlib.util.module_from_spec(spec)
spec.loader.exec_module(operator)


def inherited_grid():
    q=PHASE.parent/"phase_06a_figure_upgrade/source_data/archived_forecasts.npz"
    with np.load(q,allow_pickle=False) as z:
        lon,lat=np.meshgrid(z["0_x"],z["0_y"])
        mask=np.isfinite(z["0_value"])
    grid=lat[mask],lon[mask]
    assert tuple(map(operator.key,grid)) == (operator.protocol()["lat"],operator.protocol()["lon"])
    return grid


def read_cells(path, lat, lon):
    with nc.Dataset(path) as d:
        y=np.asarray(d["lat"][:]); x=np.asarray(d["lon"][:])
        iy=np.abs(y[:,None]-lat).argmin(axis=0)
        ix=np.abs(x[:,None]-(lon%360)).argmin(axis=0)
        np.testing.assert_array_equal(y[iy],lat)
        np.testing.assert_array_equal(x[ix],lon%360)
        parsed=pd.to_datetime([str(t) for t in nc.num2date(d["time"][:],d["time"].units)])
        raw=d["sst"][:].filled(np.nan)
        if raw.ndim==4:
            assert raw.shape[1]==1
            raw=raw[:,0]
        result=np.asarray(raw[:,iy,ix],dtype="<f4")
        assert np.isfinite(result).all() and np.min(result)>=-3 and np.max(result)<=40
    return parsed,result


def verify_receipt(raw):
    crts=["-CAfile",str(ASSETS/"freetsa_root.pem"),"-untrusted",str(ASSETS/"freetsa_leaf.pem")]
    for mode,path in [("-queryfile",ASSETS/"staging.tsq"),("-data",raw)]:
        args=["openssl","ts","-verify",mode,str(path),"-in",str(ASSETS/"freetsa.tsr"),*crts]
        with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as p:
            stdout,stderr=p.communicate()
            if p.returncode:
                raise ValueError(stderr)
            print(mode,stdout.strip())
    code=subprocess.check_output(["openssl","ts","-reply","-in",str(ASSETS/"freetsa.tsr"),"-text"],text=True,
                                 stderr=subprocess.DEVNULL)
    print(next(line for line in code.splitlines() if line.startswith("Time stamp:")))


def stage_models(cache, checkout, stage_out, lat, lon):
    import sklearn

    cut=pd.Timestamp("2026-11-28")
    inputs=[]
    frames=[]
    for year in range(2010,2027):
        path=cache/f"frozen_shelf_{year}.nc"
        times,field=read_cells(path,lat,lon)
        end=min(pd.Timestamp(year,12,31),cut)
        assert times.equals(pd.date_range(f"{year}-01-01",end))
        inputs.append({"file":path.name,"sha256":sha256(path.read_bytes()).hexdigest()})
        frames.append(field)
    direct=cache/"oisst-avhrr-v02r01.20261128.nc"
    dates,sst=read_cells(direct,lat,lon)
    assert dates[0].normalize() == cut
    np.testing.assert_array_equal(sst[0],frames[-1][-1])
    print("Staging cutoff row matches exact NOAA final file",sha256(direct.read_bytes()).hexdigest(),flush=True)
    state=np.vstack(frames)
    frozen=operator.protocol()
    assert operator.key(state[:sum(len(x) for x in frames[:10])])==frozen["training"]
    print("Pinned numerical runtime",np.__version__,sklearn.__version__,flush=True)
    operator.H=checkout
    forecasts=operator.predict(state,cut)
    assert forecasts.shape==(2,651) and np.isfinite(forecasts).all()
    manifest=dict(kind="PHASE7 STAGING ONLY; no live issue and no prospective cohort start",
                  created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                  historical_final_input_cutoff=str(cut.date()),model_worktree=frozen["worktree"],
                  protocol_sha256=operator.sha((PARENT.parents[1]/"PROSPECTIVE_PROTOCOL.json").read_bytes()),
                  input_files=inputs,sha256_grid_lat=operator.key(lat),sha256_grid_lon=operator.key(lon),
                  sha256_state_values=operator.key(state),cells=651,
                  model_array_sha256={name:operator.key(val) for name,val in zip(frozen["model_order"],forecasts)},
                  runtime={"numpy":np.__version__,"scikit_learn":sklearn.__version__})
    envelope=io.BytesIO()
    np.savez(envelope,stage_only=np.array(True),Tree=forecasts[0],EOF=forecasts[1],
             created_utc=np.array(manifest["created_utc"]))
    envelope.seek(0)
    with np.load(envelope,allow_pickle=False) as archive:
        assert archive["stage_only"].item()
        assert archive["created_utc"].item()==manifest["created_utc"]
        for label,name in [("Tree","ExtraTrees"),("EOF","EOF-AR")]:
            assert operator.key(archive[label])==manifest["model_array_sha256"][name]
    manifest["stage_archive_sha256_in_memory"]=sha256(envelope.getvalue()).hexdigest()
    stage_out.write_text(json.dumps(manifest,indent=2)+"\\n")
    print("In-memory stage archive round-tripped with stage-only flag and verified forecast hashes")
    print("Two finite 651-cell arrays evaluated in memory. Staging manifest only",stage_out,flush=True)


def run(cache, checkout=None, stage_out=None):
    data=ASSETS/"oisst-avhrr-v02r01.20251231.nc"
    lat,lon=inherited_grid()
    dates,sst=read_cells(data,lat,lon)
    assert dates.strftime("%Y-%m-%d").tolist()==["2025-12-31"] and sst.shape==(1,651)
    print("Genuine archived final NOAA input",sha256(data.read_bytes()).hexdigest(),sst.shape)
    verify_receipt(data)
    print("Protocol SHA",operator.sha((PARENT.parents[1]/"PROSPECTIVE_PROTOCOL.json").read_bytes()))
    dates=[
        ("2026-12-17T18:00:00+00:00",False),
        ("2027-01-01T17:59:59+00:00",False),
        ("2027-01-01T18:00:00+00:00",True),
        ("2027-01-01T18:14:59+00:00",True),
        ("2027-01-01T18:15:00+00:00",False),
    ]
    for stamp,expected in dates:
        try:
            operator.live_window(dt.datetime.fromisoformat(stamp))
            accepted=True
        except ValueError:
            accepted=False
        assert accepted==expected
    try:
        read_cells(cache/"missing_exact_final.nc",lat,lon)
    except FileNotFoundError:
        print("Missing exact final file: offline intake failed closed")
    else:
        raise AssertionError("Expected missing-file diagnostic")
    frames=[]
    for year in range(2010,2020):
        dt_index,s=read_cells(cache/f"frozen_shelf_{year}.nc",lat,lon)
        assert dt_index.equals(pd.date_range(f"{year}-01-01",f"{year}-12-31"))
        frames.append(s)
    digest=operator.key(np.vstack(frames))
    target=operator.protocol()["training"]
    print("Training digest",digest)
    print("Frozen training digest",target)
    print("Training digest match",digest==target)
    if digest != target:
        print("No model evaluation or prediction recorded: reconstructed archive fails training gate.")
    else:
        print("Training authenticity gate verified. Receipt binds historical input only, not a forecast.")
    if checkout is not None:
        if digest != target or stage_out is None:
            raise ValueError("Training authenticity and an isolated staging manifest path are required")
        stage_models(cache,checkout,stage_out,lat,lon)
    print("No live issue function called. Window tests used supplied fixtures; receipt is the external staging token.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--pinned-checkout",type=Path)
    parser.add_argument("--stage-out",type=Path)
    args=parser.parse_args()
    run(args.cache,args.pinned_checkout,args.stage_out)
