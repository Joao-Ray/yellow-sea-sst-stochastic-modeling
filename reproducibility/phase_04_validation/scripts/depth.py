import json
from access import run, W

u = json.load(open("../phase_03_empirical/configs/zarr.json"))
v = {
    k.replace("24.", "17.").replace("thetao", var): val.replace(
        "5.24.", "5.17."
    ).replace("thetao", var)
    for k, val in u.items()
    if k.startswith("cmp_thetao")
    for var in ("thetao", "so")
}
v.update({k: val for k, val in u.items() if k.startswith("ost_analysed")})
run(v, "layers")
