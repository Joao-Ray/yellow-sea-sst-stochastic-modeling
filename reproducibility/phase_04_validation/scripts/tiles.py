from access import run, W
from probes import psl
import json

if __name__ == "__main__":
    cfg = json.load(open("CROSS_REGION_PROTOCOL.json"))
    url = json.load(open("../phase_03_empirical/configs/marine.json"))[
        "ostdata.meta"
    ].rsplit("/", 1)[0]
    u = {}
    for name, (west, east, south, north) in cfg["new"].items():
        iy = round((south + 90) / 0.8)
        ix = round(((west + 180) % 360) / 0.8)
        for j in range(2):
            for i in range(2):
                k = f"5.{iy + j}.{ix + i}"
                u["ost_" + k] = url + "/analysed_sst/" + k
        for y in range(2019, 2026):
            u[f"{name}{y}.nc"] = psl(y, west, east, south, north)
    run({k: v for k, v in u.items() if not (W / k).exists()}, "tiles")
