"""Chunked retry after the early annual OISST downloads timed out."""

from concurrent.futures import ThreadPoolExecutor
import calendar, json
from urllib.parse import urlencode
import netCDF4 as nc
from common import CACHE, LOGS
from acquire import fetch, ROOT

jobs = {}
for year in range(1991, 2010):
    for month in range(1, 13):
        last = calendar.monthrange(year, month)[1]
        url = f"{ROOT}/sst.day.mean.{year}.nc?"
        query = urlencode(
            dict(
                var="sst",
                north=42,
                south=31,
                west=117,
                east=128,
                horizStride=1,
                time_start=f"{year}-{month:02d}-01T00:00:00Z",
                time_end=f"{year}-{month:02d}-{last:02d}T00:00:00Z",
                timeStride=1,
                accept="netcdf4",
                disableProjSubset="on",
                addLatLon="true",
            )
        )
        jobs[f"hist{year}-{month:02d}.nc"] = url + query
with (LOGS / "climate_monthly.jsonl").open("a") as log, ThreadPoolExecutor(10) as pool:
    for info in pool.map(fetch, jobs.items()):
        log.write(json.dumps(info) + "\n")
        log.flush()
        print(info["name"], info.get("http"), info.get("bytes"), flush=True)
