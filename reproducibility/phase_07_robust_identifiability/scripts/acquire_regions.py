"""Acquire native NOAA PSL OISST subsets from the frozen Phase 7 regional boxes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.parse import urlencode

PHASE = Path(__file__).resolve().parents[1]
ROOT = "https://psl.noaa.gov/thredds/ncss/grid/Datasets/noaa.oisst.v2.highres"


def request(region, year, box, cache):
    west, east, south, north = box
    query = urlencode(dict(var="sst", north=north, south=south, west=west, east=east,
                           time_start=f"{year}-01-01T00:00:00Z", time_end=f"{year}-12-31T00:00:00Z",
                           accept="netcdf4", addLatLon="true", disableProjSubset="on"))
    url = f"{ROOT}/sst.day.mean.{year}.nc?{query}"
    name = f"{region}_{year}.nc"
    file = cache / name
    if not file.exists():
        partial = file.with_suffix(".partial")
        subprocess.run(["curl", "-fsSL", "--max-time", "120", "--retry", "2", url, "-o", partial], check=True)
        if partial.read_bytes()[:4] not in (b"\x89HDF", b"CDF\x01", b"CDF\x02"):
            raise ValueError(f"Invalid provider response: {name}")
        partial.replace(file)
    return dict(region=region, year=year, file=name, url=url,
                bytes=file.stat().st_size, sha256=sha256(file.read_bytes()).hexdigest())


def main(cache):
    cache.mkdir(parents=True, exist_ok=True)
    boxes = json.loads((PHASE/"configs/PROTOCOL.json").read_text())["regions"]["boxes_lon_lat"]
    years = {"yellow_bohai": [2019, 2020, 2021], "kuroshio_extension": range(2019, 2026),
             "central_mediterranean": range(2019, 2026)}
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(request, r, y, boxes[r], cache) for r, ys in years.items() for y in ys]
        rows = [job.result() for job in jobs]
    (PHASE/"source_data/REGIONAL_INPUTS.json").write_text(json.dumps(rows, indent=2)+"\n")
    print(f"Downloaded/hash-inventoried {len(rows)} native OISST year subsets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    main(parser.parse_args().cache)
