from base import *
from download import fetch, ThreadPoolExecutor
import h5py


def sample(date):
    day = str(date.date())
    name = "cal" + day
    path = P / name
    dst = P / (name + ".npz")
    if dst.exists():
        return
    fetch(
        (
            name,
            f"https://data.remss.com/amsr2/ocean/L3/v08.2/daily/{day[:4]}/RSS_AMSR2_ocean_L3_daily_{day}_v08.2.nc",
        )
    )
    if not path.exists():
        return
    with h5py.File(path) as f:
        assert (
            f.attrs["version"] == b"8.2"
            and day in f["time"].attrs["units"].decode()
            and list(f["pass"][:]) == [1, 2]
        )
        ix = tuple(
            slice(*np.searchsorted(f[k][:], bounds))
            for k, bounds in [("lat", [31, 42]), ("lon", [117, 128])]
        )
        m = np.load(C / "cube.npz")["a"]
        yy, xx = np.meshgrid(f["lat"][ix[0]], f["lon"][ix[1]], indexing="ij")
        assert np.array_equal(yy[m], lat) and np.array_equal(xx[m], lon)
        sub = lambda k: f[k][(1,) + ix][m]
        y = sub("SST").astype(float)
        time = sub("time")
        use = (y >= -3) & (y <= 35) & (time >= 0) & (time < 24)
        for k in ["land", "coast", "sea_ice", "noobs"]:
            use &= sub(k + "_mask") == 0
        np.savez(dst, y=np.where(use, y, np.nan))
    path.unlink()


with ThreadPoolExecutor(4) as pool:
    list(
        pool.map(
            sample,
            [d for d in pd.date_range("2017-01-01", "2019-12-31") if d.day in (1, 15)],
        )
    )
