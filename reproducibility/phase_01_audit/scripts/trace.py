from core import *
import gzip, ast

# Canonicalize archive member order to the historical downloader before comparison.
for path in cache.glob("20????.npz"):
    with np.load(path) as z:
        data = {
            k: z[k]
            for k in "lat lon time sst quality_level platform_type platform_id iquam_flags sst_flags source_index".split()
        }
    out = path.with_suffix(".sorted.npz")
    np.savez_compressed(out, **data)
    assert all(
        (
            np.array_equal(data[k], v, equal_nan=True)
            if v.dtype.kind == "f"
            else np.array_equal(data[k], v)
        )
        for k, v in np.load(out).items()
    )
    out.replace(path)
p = cache / "1949"
assert hashlib.sha256(p.read_bytes()).hexdigest() == items[1949]["historical_hash"]
probe = (H / "docs/audit_2026-11-06/provenance/match_icoads_probe.py").read_text()
fields = ast.literal_eval(
    next(line[7:] for line in probe.splitlines() if line.startswith("fields="))
)
r = []
for line in gzip.decompress(p.read_bytes()).decode("ascii").splitlines():
    if line[34:43].strip() != "2200101":
        continue
    i = 0
    obs = {}
    for k, n in fields:
        obs[k] = line[i : i + n].strip()
        i += n
    r.append(
        [
            int(obs["HR"]) / 100,
            int(obs["LAT"]) / 100,
            int(obs["LON"]) / 100,
            float(obs["SST"] or "nan") / 10,
        ]
    )
df = pd.DataFrame(dict(np.load(cache / "202301.npz")))
df["hour"] = (
    df.time.astype(float)
    - (pd.Timestamp("2023-01-01") - pd.Timestamp("1981-01-01")).total_seconds()
) / 3600
x = df[
    (df.platform_id == "2200101")
    & df.hour.between(0, 24, inclusive="left")
    & (df.quality_level == 5)
    & ((df.sst_flags & 1) == 0)
].copy()
cnt = 0
for a in x.itertuples():
    cnt += any(
        a.hour == h
        and abs(a.lat - y) <= 0.005
        and abs(a.lon - z) <= 0.005
        and abs(a.sst - 273.15 - t) <= 0.05
        for h, y, z, t in r
    )
print(
    "ICOADS records, iQuam records, matched UTC and source precision",
    len(r),
    len(x),
    cnt,
)
