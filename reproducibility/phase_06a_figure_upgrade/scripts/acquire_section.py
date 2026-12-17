"""Extract two monthly GLORYS12 profiles along one native latitude.

Usage: python scripts/acquire_section.py /path/to/cache
Raw chunks are cached outside the repository; the output stores their checksums.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
from numcodecs import get_codec

BASE = (
    "https://s3.waw3-1.cloudferro.com/mdl-arco-geo-025/arco/GLOBAL_MULTIYEAR_PHY_001_030/"
    "cmems_mod_glo_phy_my_0.083deg_P1M-m_202311/geoChunked.zarr"
)
DATA = Path(__file__).resolve().parents[1] / "source_data"


def acquire(cache):
    cache.mkdir(parents=True, exist_ok=True)
    inputs = {}

    def fetch(key):
        path = cache / key.replace("/", "_")
        if not path.exists():
            temp = path.with_name(path.name + ".part")
            subprocess.run(["curl", "-fsSL", "--max-time", "30", "--retry", "2",
                            f"{BASE}/{key}", "-o", temp], check=True)
            temp.replace(path)
        content = path.read_bytes()
        inputs[key] = {"url": f"{BASE}/{key}", "bytes": len(content),
                       "sha256": sha256(content).hexdigest()}
        return content

    metadata = json.loads(fetch(".zmetadata"))["metadata"]

    def decode(var, key):
        conf = metadata[f"{var}/.zarray"]
        raw = get_codec(conf["compressor"]).decode(fetch(f"{var}/{key}"))
        return np.frombuffer(raw, dtype=conf["dtype"]).reshape(conf["chunks"])

    lon = decode("longitude", "0")
    lat = decode("latitude", "0")
    dep = -decode("elevation", "0")
    time = np.concatenate([decode("time", "0"), decode("time", "1")])[
        :metadata["time/.zarray"]["shape"][0]]
    dates = pd.to_datetime(time, unit="h", origin="1950-01-01")
    iy = int(np.argmin(np.abs(lat - 35.5)))
    ix = np.flatnonzero((lon >= 120) & (lon <= 125.5))
    iz = np.flatnonzero(dep <= 105)
    months = ["2024-02", "2024-08"]
    ti = [int(np.flatnonzero(dates.strftime("%Y-%m") == month).item()) for month in months]
    nt, nz, ny, nx = metadata["thetao/.zarray"]["chunks"]
    chunks = sorted({(t//nt, z//nz, iy//ny, x//nx) for t in ti for z in iz for x in ix})
    with ThreadPoolExecutor(max_workers=5) as executor:
        values = dict(zip(chunks, executor.map(lambda c: decode("thetao", ".".join(map(str, c))), chunks)))
    attrs = metadata["thetao/.zattrs"]
    fill = metadata["thetao/.zarray"]["fill_value"]
    rows = []
    for month, t in zip(months, ti):
        for z in iz:
            for x in ix:
                key = (t//nt, z//nz, iy//ny, x//nx)
                raw = values[key][t % nt, z % nz, iy % ny, x % nx]
                value = raw * attrs["scale_factor"] + attrs["add_offset"] if raw != fill else np.nan
                rows.append((month, float(lon[x]), float(lat[iy]), float(dep[z]), value))
    out = pd.DataFrame(rows, columns=["month", "lon", "lat", "depth_m", "potential_temp_deg_c"])
    assert out.groupby("month").potential_temp_deg_c.count().min() > 500
    assert out.potential_temp_deg_c.dropna().between(-2.5, 38).all()
    out.to_csv(DATA / "glorys_section.csv", index=False)
    (DATA / "glorys_section_provenance.json").write_text(
        json.dumps({"source": BASE, "licence": "Copernicus Marine Service data licence",
                    "doi": "10.48670/moi-00021", "latitude": float(lat[iy]),
                    "chunks": {k: inputs[k] for k in sorted(inputs)}}, indent=2) + "\n")
    print(out.groupby("month").potential_temp_deg_c.agg(["count", "min", "max"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    acquire(parser.parse_args().cache)
