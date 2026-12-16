"""Audit the inherited Git tree, active inputs and publication provenance."""

from common import *
from collections import Counter
import subprocess, json, re
import netCDF4

base = "ba630a2"
all_paths = subprocess.check_output(
    ["git", "ls-tree", "-r", "--name-only", base], cwd=REPO, text=True
).splitlines()
rows = []
reference_rows = []
for rel in all_paths:
    p = REPO / rel
    if not (rel.startswith(("reproducibility/phase_0", "paper/", "src/", "tests/"))):
        continue
    # Each source artefact is hashed from checked-out baseline bytes.
    cat = p.suffix.lower()
    meta = ""
    if cat in (".md", ".tex", ".py", ".json", ".csv", ".txt", ".jsonl"):
        s = p.read_text(errors="replace")
        meta = str(len(s.splitlines()))
        if cat in (".md", ".tex"):
            for doi in set(re.findall(r"10\.\d{4,9}/[^\s,<>]+", s)):
                reference_rows.append(dict(path=rel, doi=doi.rstrip(".),];")))
    elif cat == ".pdf":
        txt = subprocess.check_output(
            ["pdftotext", str(p), "-"], text=True, errors="replace"
        )
        meta = str(len(txt.split("\f")) - 1)
    elif cat == ".npz":
        with np.load(p, allow_pickle=False) as a:
            meta = " ".join(f"{k}:{a[k].shape}" for k in a.files)
    rows.append(
        dict(
            path=rel,
            bytes=p.stat().st_size,
            sha256=hashfile(p),
            extension=cat,
            lines_pages_arrays=meta,
        )
    )
pd.DataFrame(rows).to_csv(LOGS / "inherited_inventory.csv", index=False)
pd.DataFrame(reference_rows).sort_values(["path", "doi"]).to_csv(
    LOGS / "inherited_doi_mentions.csv", index=False
)
print("baseline", base, "inventory", len(rows), Counter(x["extension"] for x in rows))
manifest = []
for folder, names, note in [
    (
        SAMPLE,
        ["phase2_fields.npz", "cube.npz", "yellow_bohai_forcing.csv"],
        "independently generated Phase 1–3 caches",
    ),
    (
        PHASE3_CACHE,
        [
            "f30.npz",
            "f46.npz",
            "environment.npz",
            "buoy.pkl",
            "cmpdata.meta",
            "ostdata.meta",
        ],
        "Phase 3 derived caches, do not redistribute",
    ),
]:
    for k in names:
        p = folder / k
        manifest.append(
            dict(key=k, sha256=hashfile(p), bytes=p.stat().st_size, note=note)
        )
save(manifest, "active_inputs")
parsed = [
    json.loads(s)
    for name in ["download_attempts", "catalog_probe", "climate_monthly"]
    for s in (LOGS / (name + ".jsonl")).read_text().splitlines()
]
pd.DataFrame(parsed).to_csv(LOGS / "download_manifest.csv", index=False)
from acquire import DOIS, JOURNALS

metadata = []
for name, doi in {**DOIS, "extended_verified": "10.1002/2014GL061322"}.items():
    found = False
    for fn in [f"doi_{name}.json", f"openalex_{name}.json"] + (
        {"buccheri": ["buc_doi_meta"], "extended_verified": ["correct_extended"]}.get(
            name, []
        )
    ):
        p = CACHE / fn
        if not p.exists():
            continue
        x = json.loads(p.read_text())
        if "message" in x:
            a = x["message"]
            confirmed = a["DOI"]
            title = a["title"][0]
            venue = a.get("container-title", [""])[0]
        else:
            confirmed = x["doi"].split("doi.org/")[-1]
            title = x["display_name"]
            venue = ((x.get("primary_location") or {}).get("source") or {}).get(
                "display_name", ""
            )
        assert confirmed.lower() == doi.lower()
        metadata.append(
            dict(
                topic=name,
                doi=doi,
                title=title,
                venue=venue,
                verification=fn,
                status=(
                    "rejected_topic_mismatch"
                    if name in ["extended", "collocation_gnss"]
                    else "metadata_confirmed"
                ),
            )
        )
        found = True
        break
    if not found:
        metadata.append(
            dict(topic=name, doi=doi, verification="metadata unavailable in Phase 6")
        )
save(metadata, "literature_doi")
search = []
for name in JOURNALS:
    for fn in [
        f"search_{name}.json",
        f"openalex_search_{name}.json",
        f"retry_search_{name}.json",
    ]:
        path = CACHE / fn
        if not path.exists():
            continue
        a = json.loads(path.read_text())
        for rank, item in enumerate(
            a["message"]["items"] if "message" in a else a["results"], 1
        ):
            doi = item.get("DOI") or item.get("doi", "")
            if not doi:
                continue
            title = (
                item["title"][0] if isinstance(item["title"], list) else item["title"]
            )
            search.append(
                dict(search_journal=name, rank=rank, title=title, doi=doi, source=fn)
            )
for topic in ("OSSE", "sst_errors", "fixed_domain", "thermocline"):
    p = CACHE / topic
    if p.exists():
        for rank, item in enumerate(json.loads(p.read_text())["message"]["items"], 1):
            search.append(
                dict(
                    search_journal=topic,
                    rank=rank,
                    title=item["title"][0],
                    doi=item["DOI"],
                    source=topic,
                )
            )
save(search, "literature_screen")
print("download HTTP", Counter(str(x.get("http", "error")) for x in parsed))

catalog = pd.read_csv(CACHE / "tao_sst_0n140w.csv", skiprows=[1])
k = (catalog.T_25.notna()) & (catalog.QT_5025.isin([1, 2]))
assert catalog.time.is_unique and len(catalog) == 1096 and catalog.depth.eq(1).all()
table = pd.DataFrame(
    [
        dict(
            station=catalog.station.iloc[0],
            public_wmo=catalog.wmo_platform_code.iloc[0],
            latitude=catalog.latitude.iloc[0],
            longitude=catalog.longitude.iloc[0],
            depth_m=1,
            rows=len(catalog),
            valid_temperature=catalog.T_25.notna().sum(),
            qc_1_or_2=int(k.sum()),
            minimum_temp=catalog.T_25[k].min(),
            maximum_temp=catalog.T_25[k].max(),
            time_start=catalog.time.iloc[0],
            time_end=catalog.time.iloc[-1],
            assimilation_exclusion="unknown",
            license="NOAA PMEL acknowledgement requested",
        )
    ]
)
save(table, "tao_mooring")
platform = json.loads((CACHE / "cmems_platforms").read_text())["platforms"]
pcount = Counter(x["ptype"] for x in platform.values())
save(
    [
        dict(
            type=key,
            count=value,
            has_instrument=sum(
                x["inst"] != "__0" for x in platform.values() if x["ptype"] == key
            ),
        )
        for key, value in sorted(pcount.items())
    ],
    "copernicus_inventory",
)
