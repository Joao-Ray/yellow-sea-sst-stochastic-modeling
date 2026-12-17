"""Acquire native ocean fields and preserve provenance for each download.

Run with the pinned scientific Python environment and a scratch cache path.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import pandas as pd
import requests
from numcodecs import get_codec
import xarray as xr

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "source_data"
GLORYS = ("https://s3.waw3-1.cloudferro.com/mdl-arco-geo-025/arco/"
          "GLOBAL_MULTIYEAR_PHY_001_030/cmems_mod_glo_phy_my_0.083deg_P1M-m_202311/geoChunked.zarr")
HYCOM = "https://tds.hycom.org/thredds/ncss/GLBy0.08/expt_93.0"
ETOPO = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.nc"


def fetch(url, path):
    if not path.exists():
        for _ in range(3):
            try:
                response = requests.get(url, timeout=(10, 65))
                response.raise_for_status()
                path.write_bytes(response.content)
                break
            except requests.RequestException as exc:
                error = exc
        else:
            raise error
    value = path.read_bytes()
    return value, {"url": url, "bytes": len(value), "sha256": sha256(value).hexdigest()}


def glorys(cache):
    inventory = {}

    def zarr(key):
        url = f"{GLORYS}/{key}"
        try:
            value, inventory[key] = fetch(url, cache / key.replace("/", "_"))
        except requests.HTTPError as exc:
            # Public sparse-store requests may return AccessDenied for absent chunks.
            # Record the actual response and keep the whole chunk masked.
            if exc.response.status_code not in (403, 404) or "/." in url or key == ".zmetadata":
                raise
            inventory[key] = {"url": url, "status": exc.response.status_code, "masked": True}
            return None
        return value

    meta = json.loads(zarr(".zmetadata"))["metadata"]

    def decode(var, indices):
        path = ".".join(map(str, indices))
        spec = meta[f"{var}/.zarray"]
        content = zarr(f"{var}/{path}")
        if content is None:
            return np.full(spec["chunks"], spec["fill_value"], dtype=spec["dtype"])
        raw = get_codec(spec["compressor"]).decode(content)
        return np.frombuffer(raw, dtype=spec["dtype"]).reshape(spec["chunks"])

    x = decode("longitude", (0,))
    y = decode("latitude", (0,))
    depth = -decode("elevation", (0,))
    time = np.r_[decode("time", (0,)), decode("time", (1,))][:meta["time/.zarray"]["shape"][0]]
    dates = pd.to_datetime(time, unit="h", origin="1950-01-01")
    t = np.flatnonzero(dates.year == 2024)
    assert len(t) == 12
    august = t[7:8]
    ix = np.flatnonzero((x >= 117) & (x <= 128))
    iy = np.flatnonzero((y >= 31) & (y <= 42))
    result = {"x": x[ix], "y": y[iy], "months": dates[t].strftime("%Y-%m").to_numpy(dtype="U7")}

    def grid(var, selectors):
        spec = meta[f"{var}/.zarray"]
        attr = meta[f"{var}/.zattrs"]
        chunk = spec["chunks"]
        groups = [np.unique(s // stride) for s, stride in zip(selectors, chunk)]
        from itertools import product
        keys = list(product(*groups))
        out = np.full(tuple(len(s) for s in selectors), np.nan, dtype=np.float32)
        with ThreadPoolExecutor(max_workers=8) as pool:
            for key, value in zip(keys, pool.map(lambda k: decode(var, k), keys)):
                use = [np.flatnonzero(s // stride == k)
                       for s, stride, k in zip(selectors, chunk, key)]
                inner = [s[u] % stride for s, u, stride in zip(selectors, use, chunk)]
                raw = value[np.ix_(*inner)]
                out[np.ix_(*use)] = np.where(
                    raw != spec["fill_value"], raw * attr["scale_factor"] + attr["add_offset"], np.nan)
        assert np.isfinite(out).any()
        return out

    start, bottom = [int(np.argmin(abs(depth - d))) for d in (0, 40)]
    result["sst"] = grid("thetao", (t, np.array([start]), iy, ix))[:, 0]
    for var, level in [("thetao", bottom), ("so", start), ("uo", start), ("vo", start)]:
        result[var] = grid(var, (august, np.array([level]), iy, ix))[0, 0]
    result["mlotst"] = grid("mlotst", (august, iy, ix))[0]
    result["surface_m"] = depth[start]
    result["deep_m"] = depth[bottom]
    np.savez_compressed(DATA / "glorys_shelf_2024.npz", **result)
    return inventory


def geographic(cache):
    inventory = {}
    for region, extent in {"shelf": (117, 128, 31, 42), "north": (-5, 12, 50, 61)}.items():
        west, east, south, north = extent
        when = "2024-08-15T00:00:00Z"
        query = urlencode(dict(var="water_temp", west=west, east=east, south=south, north=north,
                               time_start=when, time_end=when, vertCoord=0, accept="netcdf4"))
        path = cache / f"hycom_{region}.nc"
        try:
            _, inventory[region] = fetch(f"{HYCOM}?{query}", path)
            with xr.open_dataset(path) as ds:
                assert str(ds.time.values[0])[:10] == "2024-08-15"
                t = ds.water_temp.squeeze().values
                assert np.isfinite(t).any()
                x = ds.lon.values
                y = ds.lat.values
                if region == "north":
                    west_query = urlencode(dict(var="water_temp", west=355, east=359.99,
                                                south=south, north=north, time_start=when,
                                                time_end=when, vertCoord=0, accept="netcdf4"))
                    supplement = cache / "hycom_north_west.nc"
                    _, inventory["north_west"] = fetch(f"{HYCOM}?{west_query}", supplement)
                    with xr.open_dataset(supplement) as dwest:
                        np.testing.assert_array_equal(y, dwest.lat.values)
                        assert np.array_equal(ds.time.values, dwest.time.values)
                        x = np.r_[x, dwest.lon.values]
                        t = np.c_[t, dwest.water_temp.squeeze().values]
                x = (x + 180) % 360 - 180
                order = np.argsort(x)
                np.savez_compressed(DATA / f"hycom_{region}_20240815.npz",
                                    x=x[order], y=y, temp=t[:, order])
        except (requests.RequestException, ValueError, KeyError, AssertionError) as exc:
            inventory[region] = {"url": f"{HYCOM}?{query}", "status": str(exc)}
    return inventory


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("dataset", choices=["glorys", "hycom", "etopo"])
    args = p.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    if args.dataset == "etopo":
        query = "altitude%5B(31):1:(42)%5D%5B(117):1:(128)%5D"
        path = args.cache / "etopo.nc"
        _, inventory = fetch(f"{ETOPO}?{query}", path)
        with xr.open_dataset(path) as d:
            np.savez_compressed(DATA / "etopo_shelf.npz", x=d.longitude.values,
                                y=d.latitude.values, z=d.altitude.squeeze().values)
    else:
        inventory = (glorys if args.dataset == "glorys" else geographic)(args.cache)
    (DATA / f"{args.dataset}_download.json").write_text(json.dumps(inventory, indent=2) + "\n")


if __name__ == "__main__":
    main()
