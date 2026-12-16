from probes import psl
from access import run
import json, sys

if __name__ == "__main__":
    if sys.argv[1] == "climate":
        run({"hist%d.nc" % y: psl(y) for y in range(1991, 2023)}, "climate")
    else:
        u = json.load(open("../phase_03_empirical/configs/zarr.json"))
        z = {k: v for k, v in u.items() if k.startswith("cmp") and "siconc" not in k}
        z.update(
            {
                k.replace("thetao", "so"): v.replace("/thetao/", "/so/")
                for k, v in u.items()
                if k.startswith("cmp_thetao")
            }
        )
        for k, v in u.items():
            if k.startswith("ost") and "analysed" not in k:
                z[k] = v
        run(z, "marine")
