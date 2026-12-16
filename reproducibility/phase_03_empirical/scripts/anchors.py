from base import *
import xarray as xr
from scipy.spatial.distance import cdist
from src.statistics.bootstrap_inference import draws

# UTC-hour and footprint checks, identical daily mask
sea = np.load(C / "cube.npz")["a"]
times = np.vstack(
    [np.load(C / (str(day.date()) + ".npz"))["time"][1, sea] for day in dates]
)
f = forecasts(30)
g = f["EOF"] - f["Tree"]
# Argo adjusted P,T only if both available and good. Otherwise R-mode good raw.
data = []
for path in sorted(P.glob("arg[0-9]*.nc")):
    with xr.open_dataset(path) as ds:
        for p in range(ds.sizes["N_PROF"]):
            a = ds.isel(N_PROF=p)
            if a.JULD_QC.item() != b"1" or a.POSITION_QC.item() != b"1":
                continue
            suffix = "" if a.DATA_MODE.item() == b"R" else "_ADJUSTED"
            pres = a["PRES" + suffix].values
            temp = a["TEMP" + suffix].values
            keep = (
                (a["PRES" + suffix + "_QC"].values == b"1")
                & (a["TEMP" + suffix + "_QC"].values == b"1")
                & np.isfinite(pres + temp)
                & (pres >= 0)
            )
            if not keep.any():
                continue
            yy, xx = float(a.LATITUDE), float(a.LONGITUDE)
            h = (
                np.sin(np.radians((lat - yy) / 2)) ** 2
                + np.cos(np.radians(lat))
                * np.cos(np.radians(yy))
                * np.sin(np.radians((lon - xx) / 2)) ** 2
            )
            d = 12742.0176 * np.arcsin(np.sqrt(h))
            i = d.argmin()
            if d[i] > 20:
                continue
            j = np.argmin(np.where(keep, pres, np.inf))
            utc = pd.Timestamp(a.JULD.values)
            t = dates.get_indexer([utc.normalize()])[0]
            if t < 0:
                continue
            near = keep & (pres <= 10)
            diff = np.ptp(temp[near]) if sum(near) > 1 else np.nan
            data.append(
                dict(
                    utc=utc,
                    day=t,
                    cell=i,
                    pressure=pres[j],
                    temp=temp[j],
                    dist=d[i],
                    upper10_range=diff,
                    precision=a.TEMP_ADJUSTED_ERROR.values[j],
                    platform=a.PLATFORM_NUMBER.item(),
                    mode=a.DATA_MODE.item(),
                )
            )
ar = pd.DataFrame(data)
print(
    "Argo",
    len(ar),
    ar.platform.nunique(),
    ar["mode"].value_counts().to_dict(),
    ar.pressure.describe().to_dict(),
    "≤5",
    sum(ar.pressure <= 5),
    "reported adjusted errors",
    ar.precision.notna().sum(),
    "median range",
    ar.upper10_range.median(),
)
iq = pd.read_pickle(P / "buoy.pkl")
summ = []
for label, v in [("Argo5", ar[ar.pressure <= 5].copy()), ("iQuam", iq.copy())]:
    i, j = v.day.values, v.cell.values
    v["gap"] = abs(
        (v.utc - v.utc.dt.normalize()).dt.total_seconds() / 3600 - times[i, j]
    )
    v["O"] = O[i, j] - v.temp
    v["A"] = S[i, j] - v.temp
    v["g"] = g[i, j]
    v["joint"] = v.A.notna() & (v.gap <= 3)
    keys = sorted(
        v.platform.unique(), key=lambda s: hashlib.sha256(str(s).encode()).hexdigest()
    )
    held = keys[::3]
    print(
        label,
        "platforms",
        len(keys),
        "hold",
        len(held),
        "joint",
        sum(v.joint),
        "both",
        v.A.notna().sum(),
    )
    for split, idx in [
        ("all", np.ones(len(v), bool)),
        ("cal", (v.utc.dt.year <= 2024) & ~v.platform.isin(held)),
        ("hold", (v.utc.dt.year == 2025) & v.platform.isin(held)),
    ]:
        for group, keep in [
            ("available", idx),
            ("joint3h", idx & v.joint),
            ("joint1h10km", idx & v.joint & (v.gap <= 1) & (v.dist <= 10)),
        ]:
            for k in ["O", "A"]:
                a = v[keep & v[k].notna()].copy()
                row = dict(
                    source=label,
                    split=split,
                    group=group,
                    product=k,
                    records=len(a),
                    days=a.day.nunique(),
                    platforms=a.platform.nunique(),
                )
                if len(a):
                    u = a[k]
                    vals = pd.DataFrame(
                        dict(
                            bias=u,
                            mse=u**2,
                            proj=a.g * u,
                            g2=a.g**2,
                            sea_gap=a.dist,
                            utc_gap=a.gap,
                            oa=a.O * a.A,
                            O=a.O,
                            A=a.A,
                        )
                    )
                    dailyvalues = (
                        vals.groupby([a.day, a.platform]).mean().groupby(level=0).mean()
                    )
                    m = dailyvalues.mean()
                    row.update(
                        rms=np.sqrt(m.mse),
                        bias=m.bias,
                        variance=m.mse - m.bias**2,
                        directional=m.proj / np.sqrt(m.g2),
                        km=m.sea_gap,
                        hours=m.utc_gap if k == "A" or group != "available" else np.nan,
                        cross=m.oa - m.O * m.A if group != "available" else np.nan,
                    )
                    if len(dailyvalues) > 100:
                        x = dailyvalues.mse.reindex(
                            range(int(a.day.min()), int(a.day.max()) + 1)
                        ).values
                        rep = np.sqrt(np.nanmean(x[draws(len(x), 30, 999, 30231)], 1))
                        row.update(
                            rms_p025=np.nanquantile(rep, 0.025),
                            rms_p975=np.nanquantile(rep, 0.975),
                        )
                summ.append(row)
save(summ, "anchor")
print(pd.DataFrame(summ).query("group=='joint3h'").round(4).to_string(index=False))
