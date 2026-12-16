from pathlib import Path
from urllib.parse import urljoin
import json, pandas as pd

P = Path("/tmp/p3")
e = json.load(open("configs/extra.json"))
u = {}
for k in ["cmp", "ost"]:
    for x in json.load(open(P / k))["links"]:
        if "dataset.stac" in x["href"] and (
            k == "ost" or "P1M-m" in x["href"] and "climatology" not in x["href"]
        ):
            u[k + "data"] = urljoin(e[k], x["href"])
u["argoML.nc"] = (
    "https://mixedlayer.ucsd.edu/data/Argo_mixedlayers_monthlyclim_04142022.nc"
)
u["woa1.nc"] = e["woa8"].replace("0.25", "1.00").replace("_04.nc", "_01.nc")
u["pre.nc"] = e["oisst"] + "oisst-avhrr-v02r01.20261201_preliminary.nc"
u["Nov"] = e["oisst"].replace("202612", "202611")
u["buc2"] = "https://www.sciencedirect.com/science/article/pii/S0304407625001228"
u["buc3"] = (
    "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.jeconom.2025.106068?fields=title,openAccessPdf"
)
u["yref"] = (
    "https://api.openalex.org/works/https://doi.org/10.1016/j.ocemod.2022.102067"
)
for k in ["time", "latitude", "longitude"]:
    for a in [".zattrs", ".zarray", "0"]:
        u["era_" + k + a] = e["era5"].replace(
            "10m_u_component_of_wind/.zarray", k + "/" + a
        )
for k in ["u", "v"]:
    for m in range(1, 13):
        t = int(
            (pd.Timestamp(2023, m, 1) - pd.Timestamp(1900, 1, 1))
            / pd.Timedelta(hours=1)
        )
        u[f"era{k}{m}"] = (
            e["era5"].replace("_u_", f"_{k}_").replace(".zarray", f"{t}.0.0")
        )
argo = []
for df in pd.read_csv(P / "argo.gz", comment="#", chunksize=50000):
    argo.append(
        df[
            (df.latitude.between(31, 42))
            & (df.longitude.between(117, 128))
            & (df.date >= 20230101000000)
            & (df.date < 20260901000000)
        ]
    )
a = pd.concat(argo).sort_values("date")
a.to_csv(P / "index.csv", index=False)
print("Box profiles", len(a))
for j, r in a.iloc[:: max(1, len(a) // 12)].iloc[:12].reset_index().iterrows():
    u[f"profile{j}.nc"] = "https://data-argo.ifremer.fr/dac/" + r.file
open("configs/more.json", "w").write(json.dumps(u, indent=2))
