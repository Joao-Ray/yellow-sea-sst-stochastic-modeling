"""Extract historical provenance. Retrieve public files only to an external cache."""

import os, json, csv, hashlib, datetime, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

A = Path(__file__).resolve().parents[1]
H = Path(os.environ.get("H", "/tmp/h"))
P = H / "paper"


def read(p):
    return json.loads(p.read_text())


j = read(H / "docs/audit_2026-11-06/reproduction/raw_sst_hashes.json")
items = []


def add(k, url, sha="", path="", date=""):
    items.append(dict(product=k, url=url, historical_hash=sha, path=path, date=date))


for r in j["oisst"]:
    add("OISST", r["url"], r["sha256"], r["path"], r["path"].split("-")[-3])
for r in (
    read(P / "confirmation/results/provenance.json")
    + read(P / "independent/provenance.json")["source_acquisitions"]
):
    add(
        "AMSR2",
        r["source_url"],
        r["subset_sha256"],
        date=r["source_url"].split("_")[-2],
    )
for r in read(P / "insitu/results/provenance.json"):
    add(
        "iQuam",
        r["source_url"],
        r["subset_sha256"],
        date=r["source_url"].split("/")[-1][:6],
    )
for r in read(P / "process_transfer/results/provenance.json")["forcing_files"]:
    add("R1", r["request_url"], r.get("sha256", ""), r["path"], r["date_start"])
for n in [4302, 4303]:
    add(
        str(n),
        j["destination_boundary"]["source_url"].replace("4302", str(n)),
        j["boundary_file_sha256"] if n == 4302 else "",
    )
add(
    "NCEI",
    "https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/202301/oisst-avhrr-v02r01.20230101.nc",
)
import re

probe = (H / "docs/audit_2026-11-06/provenance/fetch_icoads_probe.py").read_text()
add(
    "ICOADS",
    re.search("URL = '([^']+)'", probe)[1],
    re.search("EXPECTED_SHA256 = '([^']+)'", probe)[1],
    date="2023-01-01",
)
cache = Path("/tmp/sst-samples")
cache.mkdir(exist_ok=True)
log = A / "logs/downloads.jsonl"


def fetch(i):
    row = items[i]
    path = cache / str(i)
    t = datetime.datetime.now(datetime.timezone.utc).isoformat()
    p = subprocess.run(
        [
            "curl",
            "-LsS",
            "--max-time",
            "220",
            "--max-filesize",
            "800000000",
            "-o",
            str(path),
            "-w",
            "%{http_code}",
            row["url"],
        ],
        capture_output=True,
        text=True,
    )
    b = path.read_bytes() if path.exists() else b""
    ok = (
        p.returncode == 0
        and p.stdout == "200"
        and (
            b.startswith((b"\x1f\x8b", b"CDF", b"\x89HDF"))
            or b"FeatureCollection" in b[:500]
        )
    )
    rec = dict(
        i=i,
        url=row["url"],
        utc=t,
        http=p.stdout,
        error=p.stderr[:200],
        size=len(b),
        sha256=hashlib.sha256(b).hexdigest() if b else "",
        signature_ok=ok,
    )
    with log.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(i, row["product"], p.stdout, ok, len(b), flush=True)
    return ok


if __name__ == "__main__":
    if "sst" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(fetch, [i for i in range(200) if i not in (0, 191, 199)]))
    if "sample" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            list(
                pool.map(
                    fetch,
                    sorted(
                        {
                            next(i for i, r in enumerate(items) if r["product"] == k)
                            for k in set(r["product"] for r in items)
                        }
                        | {191, 199, 200 + 1096}
                    ),
                )
            )
    seen = (
        {r["url"]: r for r in map(json.loads, log.read_text().splitlines())}
        if log.exists()
        else {}
    )
    unique = {}
    for i, row in enumerate(items):
        if row["url"] in unique:
            assert row["historical_hash"] == unique[row["url"]]["historical_hash"]
            continue
        unique[row["url"]] = row
        row["cache_id"] = i
        row["subset_hash"] = ""
        row["historical_comparison"] = "different processing level"
        if row["product"] in ("AMSR2", "iQuam"):
            sub = cache / (row["date"] + ".npz")
            if sub.exists():
                row["subset_hash"] = hashlib.sha256(sub.read_bytes()).hexdigest()
                row["historical_comparison"] = (
                    "match"
                    if row["subset_hash"] == row["historical_hash"]
                    else "subset bytes differ"
                )
        q = seen.get(row["url"], {})
        row.update(
            http=q.get("http", ""),
            download_sha256=q.get("sha256", ""),
            status=(
                "RETRIEVED_CHECK_CONTENT"
                if q.get("signature_ok")
                else "FAILED" if q else "MISSING_NOT_FETCHED"
            ),
        )
    with (A / "DATA_MANIFEST.csv").open("w") as f:
        w = csv.DictWriter(f, items[0])
        w.writeheader()
        w.writerows(unique.values())
