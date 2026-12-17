"""Acquire a real tropical mooring example and marine catalogue metadata."""

from common import CACHE, LOGS
from acquire import fetch
from urllib.parse import quote
import json

ROOT = "https://data.pmel.noaa.gov/pmel/erddap"
jobs = {
    "tao_sst_info": ROOT + "/info/pmelTaoDySst/index.json",
    "tao_sst_dataset": ROOT + "/griddap/pmelTaoDySst.dds",
}
with (LOGS / "catalog_probe.jsonl").open("a") as out:
    for job in jobs.items():
        a = fetch(job)
        out.write(json.dumps(a) + "\n")
        print(a["name"], a.get("http"), a.get("bytes"))
    select = (
        "station,wmo_platform_code,latitude,longitude,time,depth,T_25,QT_5025,ST_6025"
    )
    constraints = [
        "latitude=0",
        "longitude=220",
        "time>=2023-01-01T00:00:00Z",
        "time<2026-01-01T00:00:00Z",
    ]
    url = (
        ROOT
        + "/tabledap/pmelTaoDySst.csv?"
        + select
        + "&"
        + "&".join(quote(q, safe="") for q in constraints)
    )
    a = fetch(("tao_sst_0n140w.csv", url))
    out.write(json.dumps(a) + "\n")
    print(a["name"], a.get("http"), a.get("bytes"))
