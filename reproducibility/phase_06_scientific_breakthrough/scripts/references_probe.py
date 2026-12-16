"""Verify the bibliographic match, including titles of collocation searches."""

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
import json
from common import LOGS
from acquire import fetch

jobs = {
    "correct_extended": "https://api.openalex.org/works/https://doi.org/10.1002/2014GL061322",
    "correct_correlated": "https://api.openalex.org/works/https://doi.org/10.1109/TGRS.2015.2501038",
}
for key, title in {
    "OSSE": "observing system simulation experiments ocean sea surface temperature sampling observing network",
    "sst_errors": "sea surface temperature depth satellite microwave subskin uncertainty biases calibration",
    "fixed_domain": "partial identification support function minimum enclosing ball forecast rankings",
    "thermocline": "Yellow Sea in situ observations thermal stratification heat budget tidal fronts",
}.items():
    jobs[key] = "https://api.crossref.org/works?" + urlencode(
        {"query.bibliographic": title, "rows": 5}
    )
with (LOGS / "catalog_probe.jsonl").open("a") as log, ThreadPoolExecutor(3) as pool:
    for row in pool.map(fetch, jobs.items()):
        log.write(json.dumps(row) + "\n")
        log.flush()
        print(row["name"], row.get("http"), row.get("bytes"), flush=True)
