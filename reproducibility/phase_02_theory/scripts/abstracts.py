"""Retrieve open bibliographic records by DOI, never redistribute full text."""

import requests, time, json, csv, hashlib
from pathlib import Path

L = Path(__file__).resolve().parents[1] / "logs"
idx = {
    x["id"]: x
    for name in ["search", "focused"]
    for x in csv.DictReader(open(L / (name + ".csv")))
}
with open(L / "abstract_check.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "doi", "http", "abstract_words", "sha256", "oa_url"])
    for (
        i
    ) in "60.0 31.5 31.3 61.1 50.0 10.1 51.0 53.0 15.0 18.0 43.2 54.0 14.0 12.0 52.0 62.1 0.3".split():
        doi = idx[i]["DOI"]
        try:
            r = requests.get(
                "https://api.openalex.org/works/https://doi.org/" + doi, timeout=20
            )
            obj = r.json() if r.ok else {}
            inv = obj.get("abstract_inverted_index") or {}
            a = " ".join(
                s for p, s in sorted((p, s) for s, pp in inv.items() for p in pp)
            )
            Path("/tmp/ref" + i).write_text(a)
            w.writerow(
                [
                    i,
                    doi,
                    r.status_code,
                    len(a.split()),
                    hashlib.sha256(a.encode()).hexdigest() if a else "",
                    obj.get("open_access", {}).get("oa_url", ""),
                ]
            )
            f.flush()
            if r.status_code == 429:
                break
        except Exception as e:
            print(i, type(e).__name__)
        time.sleep(1.2)
