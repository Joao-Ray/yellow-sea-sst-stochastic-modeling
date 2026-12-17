"""Retrospective regional transfer with a physically fixed grid and daily loss."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import netCDF4 as nc
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge

PHASE = Path(__file__).resolve().parents[1]


def load(cache, region, years, box):
    manifest = json.loads((PHASE/"source_data/REGIONAL_INPUTS.json").read_text())
    supported = {r["year"]: r for r in manifest if r["region"] == region}
    fields = []
    west, east, south, north = box
    for year in years:
        record = supported[year]
        raw = cache / record["file"]
        if sha256(raw.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"Archive does not match frozen retrieval: {raw}")
        with nc.Dataset(raw) as f:
            date = pd.to_datetime([str(d) for d in nc.num2date(f["time"][:], f["time"].units)])
            assert date.equals(pd.date_range(f"{year}-01-01", f"{year}-12-31"))
            value = f["sst"][:].filled(np.nan)
            lat, lon = np.meshgrid(np.asarray(f["lat"][:]), np.asarray(f["lon"][:]), indexing="ij")
            select = (lat >= south) & (lat <= north) & (lon >= west) & (lon <= east)
            if not fields:
                coords = (lat[select], lon[select])
            else:
                np.testing.assert_equal([lat[select],lon[select]], coords)
            fields.append(pd.DataFrame(value[:,select], index=date))
    field = pd.concat(fields)
    # Wet support from source training, before looking at destination scores.
    mask = np.isfinite(field.loc[:"2021"].to_numpy()).all(axis=0)
    result = field.loc[:, mask]
    if not np.isfinite(result.to_numpy()).all():
        raise ValueError(f"Missing dates or inferred sea cells in {region}")
    return result, coords[0][mask], coords[1][mask]


def features(field, scaled):
    a = field.to_numpy(dtype=np.float64)
    training = a[field.index.year < 2022]
    mean = training.mean(axis=0) if scaled else 0
    sd = training.std(axis=0) if scaled else 1
    z = (a-mean)/sd
    angle = 2*np.pi*field.index.dayofyear.to_numpy()/365.25
    feats = np.stack([np.roll(z,lag,axis=0) for lag in [30,37,60]] +
                     [np.broadcast_to(g(angle)[:,None],a.shape) for g in [np.sin,np.cos]], axis=-1)
    feats[:60] = np.nan
    return z,feats,mean,sd


def fit(field, scaled):
    z,x,_,_ = features(field,scaled)
    use = (field.index.year < 2022) & (np.arange(len(field)) >= 76)
    a = z[use].ravel()
    b = x[use].reshape(-1,5)
    j = np.linspace(0,len(a)-1,min(20000,len(a)),dtype=int)
    return [m.fit(b[j],a[j]) for m in [Ridge(alpha=1),
            ExtraTreesRegressor(n_estimators=64,min_samples_leaf=20,max_features=1.0,
                                random_state=41602,n_jobs=2)]]


def block_summary(x, seed, block=60, replicates=4999):
    rng = np.random.default_rng(seed)
    n = len(x)
    blocks = (n+block-1)//block
    start = rng.integers(n,size=(replicates,blocks))
    ix = (start[:,:,None]+np.arange(block)[None,None,:])%n
    replay = x[ix.reshape(replicates,-1)[:,:n]].mean(axis=1)
    estimate = float(np.mean(x))
    lo,hi = np.quantile(replay,[.025,.975])
    p = (1+np.sum(np.abs(replay-estimate)>=abs(estimate)))/(replicates+1)
    return estimate,lo,hi,p


def main(cache):
    protocol = json.loads((PHASE/"configs/PROTOCOL.json").read_text())
    boxes = protocol["regions"]["boxes_lon_lat"]
    source, _, _ = load(cache,"yellow_bohai",range(2019,2022),boxes["yellow_bohai"])
    fits = {mode:fit(source,scaled=mode=="scaled") for mode in ["direct","scaled"]}
    daily, summaries, supports = [], [], []
    for region in ["kuroshio_extension","central_mediterranean"]:
        target, lat, lon = load(cache,region,range(2019,2026),boxes[region])
        for a,b in zip(lat,lon):
            supports.append(dict(region=region,latitude=a,longitude=b,area_weight_raw=np.cos(np.deg2rad(a))))
        weights = np.cos(np.deg2rad(lat)); weights /= weights.sum()
        for mode in ["direct","scaled","local_scaled"]:
            models = fits[mode] if mode in fits else fit(target,scaled=True)
            _, x, mean, sd = features(target, mode!="direct")
            for year in [2024,2025]:
                use = target.index.year == year
                grid = x[use].shape[:2]
                y = target.to_numpy()[use]
                errors = [(m.predict(x[use].reshape(-1,5)).reshape(grid)*sd+mean-y)**2 for m in models]
                r,t = (v @ weights for v in errors)
                values = r-t
                est,lo,hi,p = block_summary(values,731925)
                daily.extend(dict(region=region,mode=mode,date=str(d.date()),ridge_mse=a,
                                  tree_mse=b,contrast=a-b,cells=len(lat))
                             for d,a,b in zip(target.index[use],r,t))
                summaries.append(dict(region=region,mode=mode,year=year,cells=len(lat),days=len(values),
                                      ridge_rmse=np.sqrt(r.mean()),tree_rmse=np.sqrt(t.mean()),
                                      estimate=est,lo=lo,hi=hi,p_value=p))
    summary=pd.DataFrame(summaries)
    primary=summary.loc[summary["mode"].eq("direct")].sort_values("p_value")
    summary.loc[primary.index,"p_holm"] = np.maximum.accumulate(np.minimum(1,primary.p_value.to_numpy()*[4,3,2,1]))
    summary["passes_directional_gate"] = ((summary.p_holm<.05) & ((summary.lo>.1)|(summary.hi<-.1)))
    summary.to_csv(PHASE/"results/regional_scores.csv",index=False)
    pd.DataFrame(daily).to_csv(PHASE/"source_data/regional_daily_loss.csv",index=False)
    pd.DataFrame(supports).to_csv(PHASE/"source_data/regional_cell_support.csv",index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    main(parser.parse_args().cache)
