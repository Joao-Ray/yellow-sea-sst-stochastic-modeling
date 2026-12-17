"""Retry selected metadata and monthly archive transfer by documented endpoints."""

import json
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlencode, urljoin
from acquire import ENDPOINTS, DOIS, JOURNALS, fetch, ROOT
from common import CACHE, LOGS

jobs = {}
for name, doi in DOIS.items():
    if not (CACHE / f"doi_{name}.json").exists():
        jobs[f"openalex_{name}.json"] = (
            "https://api.openalex.org/works/https://doi.org/" + doi
        )
for journal, issn in JOURNALS.items():
    if not (CACHE / f"search_{journal}.json").exists():
        query = urlencode(
            {
                "filter": f"primary_location.source.issn:{issn}",
                "search": "sea surface temperature uncertainty observation forecast error",
                "per-page": 5,
            }
        )
        jobs[f"openalex_search_{journal}.json"] = (
            "https://api.openalex.org/works?" + query
        )
for key, phrase in [
    ("cop_multi", "easycora_irr_202611"),
    ("cop_insitu", "na_irr_202311--ext--history"),
]:
    p = CACHE / key
    if p.exists():
        for link in json.loads(p.read_text())["links"]:
            if link["rel"] == "item" and phrase in link["href"]:
                jobs[key + "_history"] = urljoin(ENDPOINTS[key], link["href"])
jobs.update(
    {
        "oceansites_thredds": "https://www.ncei.noaa.gov/thredds-ocean/catalog/oceansites/catalog.xml",
        "oceansites_public": "https://data-oceansites.ifremer.fr/",
        "oceansites_ifremer_index": "https://data-oceansites.ifremer.fr/oceansites_index.txt",
        "cop_insitu_doc": "https://data.marine.copernicus.eu/product/INSITU_GLO_PHY_TS_DISCRETE_MY_013_001/description",
        "fes": "https://www.aviso.altimetry.fr/en/data/products/auxiliary-products/global-tide-fes.html",
        "buc_doi_meta": "https://api.crossref.org/works/10.1016%2Fj.jeconom.2025.106068",
        "buc_pdf_attempt": "https://content.openalex.org/works/W4412902788.pdf",
    }
)
# Try one month with the former phase's successful full-grid endpoint parameters.
query = urlencode(
    dict(
        var="sst",
        north=42,
        south=31,
        west=117,
        east=128,
        horizStride=1,
        time_start="1991-01-01T00:00:00Z",
        time_end="1991-01-31T00:00:00Z",
        timeStride=1,
        accept="netcdf4",
        addLatLon="true",
        disableProjSubset="on",
    )
)
jobs["climate_month_probe.nc"] = f"{ROOT}/sst.day.mean.1991.nc?{query}"
with (LOGS / "download_attempts.jsonl").open("a") as log, ThreadPoolExecutor(3) as pool:
    for info in pool.map(fetch, jobs.items()):
        log.write(json.dumps(info) + "\n")
        log.flush()
        print(info["name"], info.get("http"), info.get("bytes"), flush=True)
