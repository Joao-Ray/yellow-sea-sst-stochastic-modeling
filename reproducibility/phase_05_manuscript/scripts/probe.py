import requests, hashlib, json, datetime, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

W = Path(os.environ["W"])
SOURCES = {
    "KMA_portal": "https://data.kma.go.kr/data/sea/selectBuoyList.do?pgmNo=50",
    "KMA_API_catalog": "https://apihub.kma.go.kr/apiList.do?seqApi=3",
    "KHOA_catalog": "https://www.data.go.kr/data/15155516/openapi.do",
    "NDBC_alternate": "https://www.ndbc.noaa.gov/view_text_file.php?filename=22101h2024.txt.gz&dir=data/historical/stdmet/",
    "bucchieri_publisher": "https://www.sciencedirect.com/science/article/pii/S0304407625001228",
    "etopo.nc": "https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.nc?altitude[(32):2:(42)][(116):2:(128)]",
    "etopo_psl.nc": "https://psl.noaa.gov/thredds/ncss/grid/Datasets/etopo5/topo.nc?var=data&north=42&south=32&east=128&west=116&accept=netcdf",
}


def fetch(item):
    name, url = item
    row = {
        "name": name,
        "url": url,
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    try:
        r = requests.get(url, timeout=24)
        row.update(
            status=r.status_code,
            content_type=r.headers.get("Content-Type"),
            bytes=len(r.content),
            sha256=hashlib.sha256(r.content).hexdigest(),
            netcdf=r.content.startswith((b"CDF", b"\x89HDF")),
        )
        if r.ok:
            (W / ("phase5_" + name)).write_bytes(r.content)
    except requests.RequestException as exc:
        row["failure"] = type(exc).__name__
    return row


with ThreadPoolExecutor(4) as pool, open("logs/acquisition.jsonl", "a") as f:
    for x in pool.map(fetch, SOURCES.items()):
        print(json.dumps(x), file=f, flush=True)
