"""Public data acquisition. Cache raw material outside the repository."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from urllib.parse import urlencode
import requests
from common import CACHE, LOGS, PHASE3_CACHE, hashfile
import numpy as np

TILES = {
    "Kuroshio": [149.0, 150.5, 35.0, 36.5],
    "Mediterranean": [14.25, 15.75, 34.25, 35.75],
}
DOIS = {
    "buccheri": "10.1016/j.jeconom.2025.106068",
    "patton": "10.1016/j.jeconom.2010.03.034",
    "hoga": "10.1080/07350015.2021.2021923",
    "collocation": "10.1029/97JC03180",
    "extended": "10.1002/2015JD024254",
    "collocation_gnss": "10.1002/2016JD026001",
    "heat": "10.1002/2014JC010021",
    "ybcw": "10.1002/2014JC009873",
    "heatwaves": "10.1016/j.pocean.2015.12.014",
    "oisst": "10.1175/JCLI-D-20-0166.1",
    "ostia": "10.1016/j.rse.2010.10.017",
    "mcs": "10.3982/ECTA5771",
    "fixedb": "10.1017/S0266466605050565",
    "stationary": "10.1080/01621459.1994.10476870",
    "gp_design": "10.1145/1102351.1102385",
    "scores": "10.1198/016214506000001437",
    "mhw_nature": "10.1038/s41558-019-0412-1",
    "mhw_nc": "10.1038/s41467-018-03732-9",
    "manski": "10.1016/j.ijar.2004.10.006",
}
ENDPOINTS = {
    "art": "https://www.sciencedirect.com/science/article/pii/S0304407625001228",
    "buc_ssrn": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4628161",
    "buc_verona": "https://iris.univr.it/handle/11562/1166607",
    "iquam": "https://www.star.nesdis.noaa.gov/socd/sst/iquam/",
    "icoads": "https://icoads.noaa.gov/",
    "argo": "https://data-argo.ifremer.fr/",
    "kma": "https://data.kma.go.kr/data/sea/selectBuoyRltmList.do?pgmNo=52",
    "khoa": "https://www.khoa.go.kr/oceangrid/khoa/takepart/openapi/openApiObs.do",
    "cop_insitu": "https://stac.marine.copernicus.eu/metadata/INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030/product.stac.json",
    "cop_multi": "https://stac.marine.copernicus.eu/metadata/INSITU_GLO_PHY_TS_DISCRETE_MY_013_001/product.stac.json",
    "oceansites": "https://www.oceansites.org/data/index.html",
    "oceansites_index": "https://www.ncei.noaa.gov/data/oceansites/access/oceansites_index.txt",
    "cchdo": "https://cchdo.ucsd.edu/",
    "ndbc": "https://www.ndbc.noaa.gov/data/historical/stdmet/22101h2025.txt.gz",
    "tao": "https://www.pmel.noaa.gov/tao/drupal/disdel/",
    "era5": "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels",
    "soda": "https://www.fes2014.org/",
}
JOURNALS = {
    "Nature": "0028-0836",
    "Science": "0036-8075",
    "Nature_Geoscience": "1752-0894",
    "Nature_Communications": "2041-1723",
    "JPO": "0022-3670",
    "JGR_Oceans": "2169-9291",
    "Ocean_Modelling": "1463-5003",
    "Journal_of_Econometrics": "0304-4076",
    "JASA": "0162-1459",
}
ROOT = "https://psl.noaa.gov/thredds/ncss/grid/Datasets/noaa.oisst.v2.highres"


def annual(year, box):
    west, east, south, north = box
    query = dict(
        var="sst",
        north=north,
        south=south,
        west=west,
        east=east,
        time_start=f"{year}-01-01T00:00:00Z",
        time_end=f"{year}-12-31T00:00:00Z",
        accept="netcdf4",
        addLatLon="true",
        disableProjSubset="on",
    )
    return f"{ROOT}/sst.day.mean.{year}.nc?{urlencode(query)}"


def jobs():
    seq = {
        f"doi_{name}.json": f"https://api.crossref.org/works/{doi}"
        for name, doi in DOIS.items()
    }
    for label, issn in JOURNALS.items():
        query = urlencode(
            {
                "query.bibliographic": "ocean temperature observation uncertainty forecast ranking heat budgets sampling",
                "rows": 8,
            }
        )
        seq[f"search_{label}.json"] = (
            f"https://api.crossref.org/journals/{issn}/works?{query}"
        )
    seq.update(ENDPOINTS)
    for label, box in TILES.items():
        for y in range(2019, 2026):
            seq[f"{label}{y}.nc"] = annual(y, box)
    for y in range(1991, 2010):
        seq[f"clim{y}.nc"] = annual(y, [117, 128, 31, 42])
    meta = PHASE3_CACHE / "ostdata.meta"
    if meta.is_file():
        keys = json.loads(meta.read_text())["metadata"]
        assert keys["analysed_sst/.zarray"]["chunks"][-2:] == [16, 16]
        url = "https://s3.waw3-1.cloudferro.com/mdl-arco-geo-046/arco/SST_GLO_SST_L4_REP_OBSERVATIONS_010_011/METOFFICE-GLO-SST-L4-REP-OBS-SST_202003/geoChunked.zarr/analysed_sst"
        for west, east, south, north in TILES.values():
            for a in (
                np.rint((np.arange(south + 0.125, north, 0.25) + 89.975) * 20).astype(
                    int
                )
                // 16
            ):
                for b in (
                    np.rint(
                        (np.arange(west + 0.125, east, 0.25) + 179.975) * 20
                    ).astype(int)
                    // 16
                ):
                    seq[f"ost_5.{a}.{b}"] = f"{url}/5.{a}.{b}"
    return seq


def fetch(job):
    name, url = job
    outfile = CACHE / name
    info = dict(name=name, url=url, requested=datetime.now(timezone.utc).isoformat())
    try:
        with requests.get(url, timeout=(15, 45), stream=True) as response:
            info.update(
                http=response.status_code,
                content=response.headers.get("Content-Type"),
                modified=response.headers.get("Last-Modified"),
            )
            response.raise_for_status()
            tmp = outfile.with_name(outfile.name + ".part")
            with tmp.open("wb") as out:
                for chunk in response.iter_content(131072):
                    out.write(chunk)
                    if out.tell() > 28_000_000:
                        raise ValueError("28 MB transfer limit")
            tmp.replace(outfile)
            info.update(bytes=outfile.stat().st_size, sha256=hashfile(outfile))
    except (requests.RequestException, OSError, ValueError) as error:
        info["error"] = str(error)
    return info


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    with (LOGS / "download_attempts.jsonl").open("a") as log, ThreadPoolExecutor(
        6
    ) as executor:
        for info in executor.map(fetch, jobs().items()):
            log.write(json.dumps(info) + "\n")
            log.flush()
            print(
                info["name"],
                info.get("http"),
                info.get("bytes"),
                info.get("error", ""),
                flush=True,
            )
