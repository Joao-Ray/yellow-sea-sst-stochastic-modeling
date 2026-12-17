"""Verify public profile positions from the first 24 Phase 3 Argo candidates.

The positions supply context only. They were not used in Phase 6A verification.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import subprocess

from netCDF4 import Dataset, chartostring, num2date
import numpy as np
import pandas as pd

PHASE = Path(__file__).resolve().parents[1]


def acquire(cache):
    cache.mkdir(parents=True, exist_ok=True)
    manifest = pd.read_csv(PHASE.parent / "phase_03_empirical/DATA_MANIFEST.csv", low_memory=False)
    pool = manifest.loc[manifest["product"].eq("Argo") & manifest.url.str.endswith(".nc", na=False)]
    pool = pool.drop_duplicates("url").head(24)

    def download(entry):
        dest = cache / entry.url.rsplit("/", 1)[-1]
        if not dest.exists():
            r = subprocess.run(["curl", "-fsSL", "--max-time", "18", entry.url, "-o", dest],
                               capture_output=True)
            if r.returncode:
                return None
        return dest

    with ThreadPoolExecutor(max_workers=4) as executor:
        paths = list(executor.map(download, pool.itertuples(index=False)))

    records = []
    for row, path in zip(pool.itertuples(index=False), paths):
        record = {"url": row.url, "original_sha256": row.download_sha256, "plotted": False}
        if path is None:
            records.append(dict(record, status="download unavailable"))
            continue
        record["sha256"] = sha256(path.read_bytes()).hexdigest()
        with Dataset(path) as d:
            lat = float(d["LATITUDE"][0])
            lon = float(d["LONGITUDE"][0]) % 360
            t = num2date(d["JULD"][0], d["JULD"].units)
            platform = str(chartostring(d["PLATFORM_NUMBER"][:].filled(b" "))[0]).strip()
            pressure = d["PRES_ADJUSTED"][0].filled(np.nan)
            valid = (d["PRES_ADJUSTED_QC"][0].filled(b"0") == b"1")
            minimum = np.min(pressure[np.isfinite(pressure) & valid], initial=np.inf)
            good = d["POSITION_QC"][0] == b"1" and d["JULD_QC"][0] == b"1"
        plotted = bool(117.2 <= lon <= 126.4 and 33.2 <= lat <= 40.7 and good)
        records.append(dict(record, status="read", platform=platform, lat=lat, lon=lon,
                            time_utc=t.isoformat(), shallowest_qc1_dbar=minimum, plotted=plotted,
                            assimilation_exclusion="unknown"))
    df = pd.DataFrame(records)
    df.to_csv(PHASE / "source_data/argo_context.csv", index=False)
    print(df.groupby(["status", "plotted"]).size())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    acquire(parser.parse_args().cache)
