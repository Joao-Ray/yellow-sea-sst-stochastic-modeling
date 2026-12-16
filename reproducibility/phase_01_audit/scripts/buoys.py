from sources import *
import h5py, numpy as np


def download(i):
    p = cache / str(i)
    target = cache / (items[i]["date"] + ".npz")
    if target.exists():
        return
    if i != 1782 and not fetch(i):
        return
    with h5py.File(p) as d:
        lat, lon = d["lat"][:], d["lon"][:]
        ix = np.flatnonzero((lat >= 31) & (lat <= 42) & (lon >= 117) & (lon <= 128))
        assert "kelvin" in str(d["sst"].attrs["units"]) and "seconds since 1981" in str(
            d["time"].attrs["comment"]
        )
        data = {
            k: d[k][:][ix]
            for k in "lat lon time sst quality_level platform_type iquam_flags sst_flags".split()
        }
        data["platform_id"] = np.array(
            [s.decode() for s in d["platform_id"][:][ix]], dtype="U64"
        )
        np.savez_compressed(
            target,
            **{
                k: data[k]
                for k in "lat lon time sst quality_level platform_type platform_id iquam_flags sst_flags".split()
            },
            source_index=ix
        )
    if i != 1782:
        p.unlink()


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(download, range(1782, 1818)))
