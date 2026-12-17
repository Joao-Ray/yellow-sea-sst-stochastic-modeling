"""Verify identities from DOI registries and arXiv, and export a RIS bibliography."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

PHASE = Path(__file__).resolve().parents[1]
CATALOG = [
    ("moment", "crossref", "10.1137/S1052623401399903"),
    ("covariate", "arxiv", "1904.06019"),
    ("robust-validation", "arxiv", "2008.04267"),
    ("online", "arxiv", "2106.00170"),
    ("biased-proxies", "crossref", "10.1016/j.jeconom.2025.106068"),
    ("oisst", "datacite", "10.25921/RE9P-PT57"),
    ("glorys-methods", "crossref", "10.3389/feart.2021.698876"),
    ("teos", "datacite", "10.25607/OBP-1338"),
    ("cruise-record", "datacite", "10.17632/nnr7xnfybc.1"),
]


class ArxivMeta(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.fields = {}
        self.feed(body)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        name = values.get("name", "")
        if tag == "meta" and name.startswith("citation_"):
            self.fields.setdefault(name, []).append(values["content"])


def lookup(item, cache):
    key, source, locator = item
    uri = {"crossref": "https://api.crossref.org/works/", "datacite": "https://api.datacite.org/dois/",
           "arxiv": "https://arxiv.org/abs/"}[source]
    url = uri + locator
    if key == "moment":
        url = uri + locator.replace("/", "%2F", 1)
    source_file = cache / key if cache else None
    if source_file and source_file.exists():
        body = source_file.read_text()
    else:
        req = Request(url, headers={"User-Agent": "Yellow-Bohai SST reproducibility citation check"})
        with urlopen(req, timeout=30) as response:
            body = response.read().decode()
        if source_file:
            source_file.write_text(body)
    if source == "crossref":
        d = json.loads(body)["message"]
        title = d["title"][0]
        authors = [f"{a['family']}, {a['given']}" for a in d["author"]]
        journal = d["container-title"][0]
        year = d["published"]["date-parts"][0][0]
        doi, typ = d["DOI"], "JOUR"
        assert doi.casefold() == locator.casefold()
    elif source == "datacite":
        d = json.loads(body)["data"]["attributes"]
        title = d["titles"][0]["title"].strip()
        authors = [a["name"] for a in d["creators"]]
        journal, year = d["publisher"], d["publicationYear"]
        doi, typ = d["doi"], "RPRT" if key == "teos" else "DATA"
        assert doi.casefold() == locator.casefold()
    else:
        d = ArxivMeta(body).fields
        title, authors = d["citation_title"][0], d["citation_author"]
        journal, year = "arXiv", int(d["citation_date"][0][:4])
        assert d["citation_arxiv_id"][0] == locator
        doi, typ = f"10.48550/arXiv.{locator}", "UNPB"
    assert len(title) > 10 and all(a.strip() for a in authors)
    return dict(key=key, type=typ, title=re.sub(r"\s+", " ", title), authors=authors,
                year=year, venue=journal, doi=doi, evidence_url=url)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(lambda item: lookup(item, args.cache), CATALOG))
    out = PHASE / "citations"
    out.mkdir(exist_ok=True)
    (out / "VERIFIED_REFERENCES.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n")
    sections = []
    for item in records:
        lines = [f"TY  - {item['type']}", f"TI  - {item['title']}"]
        lines.extend(f"AU  - {name}" for name in item["authors"])
        lines.extend([f"PY  - {item['year']}", f"T2  - {item['venue']}", f"DO  - {item['doi']}",
                      f"UR  - https://doi.org/{item['doi']}", "ER  -"])
        sections.append("\n".join(lines))
    (out / "REFERENCES.ris").write_text("\n\n".join(sections) + "\n")
    print(f"Verified {len(records)} references and wrote structured metadata and RIS")


if __name__ == "__main__":
    main()
