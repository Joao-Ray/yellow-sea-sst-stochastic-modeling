import requests, json, hashlib, os, datetime, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

W = Path(os.environ["W"])


def get(item):
    k, url = item
    p = W / k
    d = dict(
        key=k, url=url, utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
    )
    try:
        if not p.exists():
            with requests.get(url, stream=True, timeout=105) as r:
                d.update(
                    status=r.status_code,
                    modified=r.headers.get("Last-Modified"),
                    mime=r.headers.get("Content-Type"),
                )
                r.raise_for_status()
                buf = bytearray()
                for part in r.iter_content(65536):
                    buf.extend(part)
                    if len(buf) > 45000000:
                        raise ValueError("size cap")
                p.write_bytes(buf)
        b = p.read_bytes()
        d.update(n=len(b), sha256=hashlib.sha256(b).hexdigest(), magic=b[:4].hex())
    except Exception as e:
        d.update(error=type(e).__name__)
    return d


def run(urls, name):
    with ThreadPoolExecutor(4) as pool, open("logs/" + name + ".jsonl", "a") as f:
        for d in pool.map(get, urls.items()):
            print(json.dumps(d), file=f, flush=True)
            print(d["key"], d.get("status"), d.get("n"), d.get("error"), flush=True)


if __name__ == "__main__":
    u = {
        "openalex": "https://api.openalex.org/works/https://doi.org/10.1016/j.jeconom.2025.106068",
        "ssrn": "https://papers.ssrn.com/sol3/Delivery.cfm/4628161.pdf?abstractid=4628161&mirid=1",
        "journal": "https://www.sciencedirect.com/science/article/pii/S0304407625001228/pdfft?isDTMRedir=true&download=true",
        "verona": "https://iris.univr.it/handle/11562/1166607",
        "james": "https://agupubs.onlinelibrary.wiley.com/doi/pdfdirect/10.1029/2025MS005424",
        "KMA": "https://data.kma.go.kr/",
        "KHOA": "https://www.khoa.go.kr/oceangrid/",
        "China": "https://www.nmdis.org.cn/",
        "GTS": "https://www.aoml.noaa.gov/phod/gdp/hourly_data.php",
        "cruise": "https://cchdo.ucsd.edu/",
        "argo": "https://data-argo.ifremer.fr/ar_index_global_prof.txt.gz",
        "oisst": "https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/202612/",
    }
    u.update(json.load(open("../phase_03_empirical/configs/stations.json")))
    run(u, "access")
