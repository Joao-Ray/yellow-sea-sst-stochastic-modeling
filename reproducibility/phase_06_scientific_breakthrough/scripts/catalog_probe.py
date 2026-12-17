"""Second public index route. Preserve responses and examine archive content type."""

from concurrent.futures import ThreadPoolExecutor
import json
from urllib.parse import urlencode
from common import CACHE, LOGS
from acquire import JOURNALS, fetch

jobs = {}
for name, issn in JOURNALS.items():
    if any(
        (CACHE / x).exists()
        for x in [f"search_{name}.json", f"openalex_search_{name}.json"]
    ):
        continue
    search = urlencode(
        {
            "query.container-title": name.replace("_", " "),
            "filter": f"issn:{issn}",
            "query.bibliographic": "ocean sea surface temperature measurement uncertainty",
            "rows": 5,
        }
    )
    jobs[f"retry_search_{name}.json"] = "https://api.crossref.org/works?" + search
jobs["tao_catalog"] = (
    "https://data.pmel.noaa.gov/pmel/erddap/search/index.json?page=1&itemsPerPage=10&searchFor=TAO%20SST"
)
jobs["ooi_catalog"] = (
    "https://erddap.dataexplorer.oceanobservatories.org/erddap/search/index.json?page=1&itemsPerPage=10&searchFor=Temperature"
)
jobs["kma_docs"] = "https://www.data.go.kr/data/15059089/openapi.do"
if (CACHE / "cop_insitu_history").exists():
    assets = json.loads((CACHE / "cop_insitu_history").read_text())["assets"]
    jobs["cmems_platforms"] = assets["platforms"]["href"]
if (CACHE / "cop_multi_history").exists():
    native = json.loads((CACHE / "cop_multi_history").read_text())["assets"]["native"][
        "href"
    ]
    jobs["cora_inventory"] = (
        native.rsplit("/native/", 1)[0]
        + "/?"
        + urlencode(
            {"list-type": 2, "prefix": native.split(".com/", 1)[1] + "/", "max-keys": 5}
        )
    )
with (LOGS / "catalog_probe.jsonl").open("a") as log, ThreadPoolExecutor(4) as pool:
    for info in pool.map(fetch, jobs.items()):
        log.write(json.dumps(info) + "\n")
        log.flush()
        print(info["name"], info.get("http"), info.get("bytes"), flush=True)
