"""Record access to official observation sources without retrieving credentials."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess

PHASE=Path(__file__).resolve().parents[1]
URLS={
    "datacite":"https://api.datacite.org/dois/10.17632/nnr7xnfybc.1",
    "mendeley_listing":"https://data.mendeley.com/public-api/datasets/nnr7xnfybc/files?folder_id=root&version=1",
    "workbook":"https://data.mendeley.com/public-files/datasets/nnr7xnfybc/files/02774a75-fa2c-4432-8973-f5e349d6b3ab/file_downloaded",
    "KMA":"https://apihub.kma.go.kr/apiList.do?seqApi=3",
    "KHOA":"https://www.data.go.kr/en/data/15155516/openapi.do",
    "ICOADS":"https://icoads.noaa.gov/",
    "Argo":"https://data-argo.ifremer.fr/",
    "iQuam":"https://www.star.nesdis.noaa.gov/socd/sst/iquam/",
    "Copernicus":"https://data.marine.copernicus.eu/product/INSITU_GLO_PHY_TS_DISCRETE_MY_013_001/description",
    "preflight_final_20261201":"https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/202612/oisst-avhrr-v02r01.20261201.nc",
}


def capture(item, cache):
    name,url=item
    path=cache/(name+".response")
    observed=datetime.now(timezone.utc).isoformat()
    p=subprocess.run(["curl","-sSL","--max-time","24","--output",str(path),
                      "--write-out","%{http_code}\t%{content_type}",url],capture_output=True,text=True)
    status,_,media=p.stdout.partition("\t")
    body=path.read_bytes() if path.exists() else b""
    return dict(item=name,url=url,request_utc=observed,status=int(status) if status.isdigit() else None,
                media=media,bytes=len(body),body_sha256=sha256(body).hexdigest() if body else None,
                curl_exit=p.returncode)


def run(cache):
    cache.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        rows=list(ex.map(lambda item:capture(item,cache),URLS.items()))
    (PHASE/"logs/data_access.json").write_text(json.dumps(rows,indent=2)+"\n")
    d=json.loads((cache/"datacite.response").read_text())["data"]["attributes"]
    listing=json.loads((cache/"mendeley_listing.response").read_text())
    subset={k:d[k] for k in ["titles","publisher","creators","publicationYear","descriptions","rightsList","url","relatedIdentifiers"]}
    for obj in listing:
        obj["content_details"].pop("download_expiry_time",None)
    (PHASE/"source_data/SURVEY_METADATA.json").write_text(
        json.dumps({"record":"10.17632/nnr7xnfybc.1","datacite":subset,"official_file_listing":listing},
                   indent=2,ensure_ascii=False)+"\n")
    print(" ".join(f"{r['item']}={r['status']}" for r in rows))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    run(parser.parse_args().cache)
