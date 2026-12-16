from access import run
import json

u = {
    "elsevier": "https://api.elsevier.com/content/article/pii/S0304407625001228?httpAccept=text/xml",
    "unpaywall_record": "https://api.openalex.org/works/W4412902788",
    "OA": "https://content.openalex.org/works/W4412902788.pdf",
    "author": "https://giorgiovocalelli.github.io/",
    "crossref": "https://api.crossref.org/works/10.1016/j.jeconom.2025.106068",
    "europe": "https://api.openaire.eu/search/publications?doi=10.1016/j.jeconom.2025.106068&format=json",
    "hal": "https://api.archives-ouvertes.fr/search/?q=doiId_s:10.1016/j.jeconom.2025.106068&fl=uri_s,fileMain_s&wt=json",
    "rss_sample": "https://data.remss.com/amsr2/ocean/L3/v08.2/daily/2024/RSS_AMSR2_ocean_L3_daily_2024-08-15_v08.2.nc",
    "coast.zip": "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip",
}
u.update(
    {
        k: v
        for k, v in json.load(open("../phase_03_empirical/configs/marine.json")).items()
        if k in ["cmpdata.meta", "ostdata.meta"]
    }
)


def psl(y, w=117, e=128, s=31, n=42):
    return f"https://psl.noaa.gov/thredds/ncss/grid/Datasets/noaa.oisst.v2.highres/sst.day.mean.{y}.nc?var=sst&north={n}&south={s}&east={e}&west={w}&horizStride=1&time_start={y}-01-01T00%3A00%3A00Z&time_end={y}-12-31T00%3A00%3A00Z&timeStride=1&accept=netcdf4&disableProjSubset=on&addLatLon=true"


if __name__ == "__main__":
    u["hist1991.nc"] = psl(1991)
    run(u, "probe")
