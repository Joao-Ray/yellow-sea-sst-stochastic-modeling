from base import *

u = {}
for prod in ["cmp", "ost"]:
    root = read(D / "configs/marine.json")[prod + "data.meta"].rsplit("/", 1)[0]
    meta = read(P / (prod + "data.meta"))["metadata"]

    def add(var, i):
        u[f"{prod}_{var}_{i}"] = f"{root}/{var}/{i}"

    for var in ["time", "latitude", "longitude"] + (
        ["elevation"] if prod == "cmp" else []
    ):
        add(var, "0")
        if var == "time":
            add(var, "1")
    if prod == "cmp":
        for i, j in set(
            zip(
                np.rint((lat + 80) * 12).astype(int) // 64,
                np.rint((lon + 180) * 12).astype(int) // 64,
            )
        ):
            for k in ["bottomT", "mlotst", "uo", "vo", "thetao", "siconc"]:
                m = meta[k + "/.zarray"]
                idx = (
                    [360 // m["chunks"][0]]
                    + ([24] if len(m["chunks"]) == 4 else [])
                    + [i, j]
                )
                add(k, ".".join(map(str, idx)))
    else:
        for i, j in set(
            zip(
                np.rint((lat + 89.975) * 20).astype(int) // 16,
                np.rint((lon + 179.975) * 20).astype(int) // 16,
            )
        ):
            add("analysed_sst", f"5.{i}.{j}")
(D / "configs/zarr.json").write_text(json.dumps(u, indent=2))
