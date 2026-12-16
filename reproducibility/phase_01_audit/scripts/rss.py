from sources import *
import numpy as np, h5py


def crop(i):
    path = cache / str(i)
    day = items[i]["date"]
    out = cache / (day + ".npz")
    if out.exists():
        return
    if i not in (200, 1296) or not path.exists():
        if not fetch(i):
            return
    try:
        with h5py.File(path) as d:
            assert (
                d.attrs["version"] == b"8.2"
                and d["SST"].attrs["units"] == b"degrees_Celsius"
            )
            assert day in d["time"].attrs["units"].decode() and list(d["pass"][:]) == [
                1,
                2,
            ]
            lat, lon = d["lat"][:], d["lon"][:]
            y, x = [
                slice(*np.searchsorted(a, b))
                for a, b in [(lat, [31, 42]), (lon, [117, 128])]
            ]
            data = {
                k: d[k][:, y, x]
                for k in "SST time land_mask coast_mask sea_ice_mask noobs_mask".split()
            }
            np.savez_compressed(out, **data, lat=lat[y], lon=lon[x])
        if i not in (200, 1296):
            path.unlink()
    except Exception as e:
        print(i, repr(e), flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(crop, list(range(1296, 1539)) + list(range(200, 1296))))
