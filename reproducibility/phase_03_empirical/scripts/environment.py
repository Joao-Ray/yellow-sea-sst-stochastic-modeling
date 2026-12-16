"""Build diagnostic-only covariates, no forecast inputs. Read Copernicus Zarr v2 by documented array coordinates."""

from base import *
from numcodecs import Blosc
import xarray as xr
from scipy.spatial import cKDTree


def decode(path, meta):
    data = (
        np.frombuffer(Blosc().decode(path.read_bytes()), dtype=meta["dtype"])
        .reshape(meta["chunks"])
        .astype(float)
    )
    if isinstance(meta["fill_value"], (float, int)):
        data[data == meta["fill_value"]] = np.nan
    return data


def field(prod, k, vertical=None):
    m = read(P / (prod + "data.meta"))["metadata"]

    def coord(k):
        attr = m[k + "/.zarray"]
        return np.concatenate(
            [
                decode(P / f"{prod}_{k}_{i}", attr)
                for i in range(int(np.ceil(attr["shape"][0] / attr["chunks"][0])))
            ]
        )[: attr["shape"][0]]

    time = pd.to_datetime(
        coord("time"),
        unit="h" if prod == "cmp" else "s",
        origin="1950-01-01" if prod == "cmp" else "1981-01-01",
    )
    if prod == "cmp":
        time = time.to_period("M")
        targets = dates.to_period("M")
    else:
        targets = dates
    ti = time.get_indexer(targets)
    y, x = coord("latitude"), coord("longitude")
    iy = np.abs(y[:, None] - lat).argmin(0)
    ix = np.abs(x[:, None] - lon).argmin(0)
    assert abs(y[iy] - lat).max() < 0.043 and abs(x[ix] - lon).max() < 0.043
    z = m[k + "/.zarray"]
    a = m[k + "/.zattrs"]
    nt, ny, nx = z["chunks"][0], *z["chunks"][-2:]
    assert (ti[ti >= 0] // nt == 5).all()
    out = np.full(O.shape, np.nan)
    for yy, xx in set(zip(iy // ny, ix // nx)):
        suffix = (
            "5." + (f"{vertical//2}." if vertical is not None else "") + f"{yy}.{xx}"
        )
        path = P / f"{prod}_{k}_{suffix}"
        if not path.exists():
            print("missing chunk", path.name)
            continue
        v = decode(path, z)
        if vertical is not None:
            v = v[:, vertical % 2]
        j = (iy // ny == yy) & (ix // nx == xx)
        out[:, j] = v[ti % nt][:, iy[j] % ny, ix[j] % nx]
    out[ti < 0] = np.nan
    out = out * a["scale_factor"] + a["add_offset"]
    if k == "analysed_sst":
        out -= 273.15
    print(
        k,
        vertical,
        a["units"],
        "min/max",
        np.nanmin(out),
        np.nanmax(out),
        "missing",
        np.isnan(out).mean(),
    )
    return out


ost = field("ost", "analysed_sst")
M = field("cmp", "mlotst")
bottom = field("cmp", "bottomT")
sub = field("cmp", "thetao", 35)
surface = field("cmp", "thetao", 49)
current = np.hypot(field("cmp", "uo", 49), field("cmp", "vo", 49))
ice = field("cmp", "siconc")
assert (
    -4 < np.nanmin(ost) < np.nanmax(ost) < 40
    and np.isnan(ost[dates > "2026-06-30"]).all()
)
with xr.open_dataset(P / "etopo.nc") as g:
    yy, xx = np.meshgrid(g.latitude.values, g.longitude.values, indexing="ij")
    land = g.altitude.values >= 0
    coast = cKDTree(np.c_[yy[land] * 111.2, xx[land] * 90]).query(
        np.c_[lat * 111.2, lon * 90]
    )[0]
    depth = -g.altitude.interp(
        latitude=xr.DataArray(lat, dims="i"), longitude=xr.DataArray(lon, dims="i")
    ).values
    depth[depth <= 0] = np.nan
    print(
        "depth",
        np.nanmin(depth),
        np.nanmax(depth),
        np.isnan(depth).sum(),
        g.altitude.units,
    )
with xr.open_dataset(P / "woa1.nc", decode_times=False) as ds:
    print("WOA23 Aug", ds.t_an.units)
    data = ds.t_an.sel(
        time=ds.time[0],
        depth=30,
        lat=xr.DataArray(lat, dims="i"),
        lon=xr.DataArray(lon, dims="i"),
        method="nearest",
    ).values
    print("WOA cells", np.isfinite(data).sum())
with xr.open_dataset(P / "argoML.nc") as ds:
    ml = ds.mld_da_mean.values[
        np.abs(ds.lat.values[:, None] - lat).argmin(0),
        np.abs(ds.lon.values[:, None] - lon).argmin(0),
    ]
    print(
        "Argo climatic MLD valid unique cells per month", ((ml > 0) & (ml < 500)).sum(0)
    )


def read_era(k):
    return decode(P / ("era_" + k + "0"), read(P / ("era_" + k + ".zarray")))


y, x = read_era("latitude"), read_era("longitude")
assert read_era("time")[0] == 0 and np.all(np.diff(read_era("time")) == 1)
ys = np.abs(y[:, None] - lat).argmin(0)
xs = np.abs(x[:, None] - lon).argmin(0)
e = []
for m in range(1, 13):
    winds = [decode(P / f"era{k}{m}", read(P / "era5"))[0, ys, xs] for k in "uv"]
    e.append(
        dict(
            month=m, mean_speed=np.hypot(*winds) @ w, missing=np.isnan(winds[0]).mean()
        )
    )
save(e, "era5_sample")
weather = pd.read_csv(C / "yellow_bohai_forcing.csv", parse_dates=["date"]).set_index(
    "date"
)
weather["wind"] = np.hypot(weather.uwnd, weather.vwnd)
weather["heat"] = (
    weather.dswrf
    - weather.uswrf
    + weather.dlwrf
    - weather.ulwrf
    - weather.lhtfl
    - weather.shtfl
)
weather["stress"] = 1.225 * 0.0013 * weather.wind**2
rain = []
for yr in (2023, 2024, 2025):
    with xr.open_dataset(P / f"rain{yr}.nc") as ds:
        assert ds.time.to_index().equals(pd.date_range(f"{yr}-01-01", f"{yr}-12-31"))
        r = ds.prate.sel(
            lat=xr.DataArray(lat, dims="i"),
            lon=xr.DataArray(lon, dims="i"),
            method="nearest",
        )
        print("rain", yr, r.units)
        rain.extend(r.values @ w * 86400)
weather.loc["2023":, "precip"] = rain
training = weather.loc[:"2019", ["wind", "heat", "stress"]].median()
print("median", training)
t = weather.reindex(dates)
t["wind_high"] = (t.wind >= training.wind).where(t.wind.notna())
t["heat_high"] = (t.heat >= training.heat).where(t.heat.notna())
t[["wind", "heat", "stress", "precip", "wind_high", "heat_high"]].to_csv(
    L / "weather.csv"
)
sea = np.load(C / "cube.npz")["a"]
flag = []
for date in dates:
    with np.load(C / (str(date.date()) + ".npz")) as g:
        flag.append(
            [g[k + "_mask"][1][sea] for k in ["land", "coast", "sea_ice", "noobs"]]
        )
np.savez(
    P / "environment.npz",
    depth=depth,
    coast=coast,
    ost=ost,
    mld=M,
    bottom=bottom,
    sub=sub,
    surface=surface,
    current=current,
    ice=ice,
    flags=np.asarray(flag),
)
