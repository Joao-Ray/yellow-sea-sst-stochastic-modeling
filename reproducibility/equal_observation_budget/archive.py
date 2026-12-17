"""Hash-check the historical archive and construct a temperature-blind match ledger."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

PHASES = Path(__file__).resolve().parents[1]
LOCK = "processed/confirmation/locked_forecasts.npz"
INSITU_METADATA = ("lat", "lon", "time", "quality_level", "platform_type",
                   "platform_id", "sst_flags", "source_index")
YEARS = range(2023, 2026)
DATES = pd.date_range("2023-01-01", "2025-12-31")


def sha(path):
    with open(path, "rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def iquam_paths():
    return [f"raw/insitu/iquam-{year}{month:02d}.npz"
            for year in YEARS for month in range(1, 13)]


def verified_paths(root):
    manifest = pd.read_csv(PHASES / "phase_04_validation/logs/archive.csv").set_index("local_relative")
    names = [LOCK, *(f"raw/confirmation/amsr2-{d.date()}.npz" for d in DATES), *iquam_paths()]
    for name in names:
        path = root / name
        if not path.is_file() or path.stat().st_size != manifest.at[name, "bytes"]:
            raise ValueError(f"Missing input or size mismatch: {name}")
        if sha(path) != manifest.at[name, "sha256"]:
            raise ValueError(f"SHA-256 mismatch: {name}")
    return names


def grid_fields(root):
    with np.load(root / LOCK, allow_pickle=False) as f:
        n = len(DATES)
        if not np.array_equal(f["dates"][:n], DATES.strftime("%Y-%m-%d")):
            raise ValueError("Archive dates differ from the Phase 4 replay")
        lat, lon, mask = (f[k] for k in ("lat", "lon", "fixed_mask"))
        O, E, T = (f[k][:n].astype(float) for k in (
            "analysis", "h30__eof_ar_increments", "h30__eof_extra_trees"))
    A = np.full_like(O, np.nan)
    hour = np.full_like(O, np.nan)
    rows, cols = np.where(mask)
    for j, date in enumerate(DATES):
        with np.load(root / f"raw/confirmation/amsr2-{date.date()}.npz", allow_pickle=False) as f:
            if not (np.array_equal(f["lat"][rows], lat) and np.array_equal(f["lon"][cols], lon)):
                raise ValueError(f"Grid mismatch at {date.date()}")
            a, t = (f[k][1, mask] for k in ("SST", "time"))
            valid = (a >= -3) & (a <= 35) & (t >= 0) & (t < 24)
            for k in ("land", "coast", "sea_ice", "noobs"):
                valid &= f[f"{k}_mask"][1, mask] == 0
            if valid.sum() >= 20:
                A[j, valid] = a[valid]
            hour[j] = t
    return lat, lon, O, A, E, T, hour


def nearest(platform_lat, platform_lon, grid_lat, grid_lon):
    # Preserve Phase 4's nearest-grid tie order and spherical distance.
    lat, lon, glat, glon = map(np.deg2rad, (platform_lat[:, None], platform_lon[:, None],
                                           grid_lat, grid_lon))
    z = (np.sin((lat - glat) / 2)**2
         + np.cos(lat) * np.cos(glat) * np.sin((lon - glon) / 2)**2)
    return 12742.0176 * np.arcsin(np.sqrt(z.min(axis=1))), z.argmin(axis=1)


def audit(root, private, out):
    names = verified_paths(root)
    lat, lon, O, A, E, T, hour = grid_fields(root)
    pieces, monthly = [], []
    for rel in iquam_paths():
        month = Path(rel).stem[-6:]
        with np.load(root / rel, allow_pickle=False) as f:
            # The SST member is deliberately absent from this read.
            b = pd.DataFrame({k: f[k] for k in INSITU_METADATA})
            has_depth = any("depth" in key.lower() for key in f.files)
        b["row"] = np.arange(len(b))
        b["month"] = int(month)
        b["utc"] = pd.Timestamp("1981-01-01") + pd.to_timedelta(b.time, unit="s")
        n_records = len(b)
        b = b.loc[
            b.quality_level.eq(5) & b.platform_type.isin([2, 3, 4, 6, 8])
            & b.platform_id.str.strip().ne("") & ((b.sst_flags.astype(int) & 3) == 0)
            & b.utc.dt.strftime("%Y%m").eq(month) & np.isfinite(b.lat) & np.isfinite(b.lon)
        ].copy()
        support = []
        for start in range(0, len(b), 2000):
            batch = b.iloc[start:start + 2000]
            support.append(nearest(batch.lat.to_numpy(float), batch.lon.to_numpy(float), lat, lon))
        b["km"] = np.concatenate([r[0] for r in support]) if support else np.empty(0)
        b["cell"] = np.concatenate([r[1] for r in support]) if support else np.empty(0, dtype=int)
        b = b.loc[b.km.le(20)].copy()
        b["date"] = b.utc.dt.normalize()
        b["day"] = DATES.get_indexer(b.date)
        i, j = b.day.to_numpy(), b.cell.to_numpy()
        hours = (b.utc - b.date).dt.total_seconds() / 3600
        b["offset_hours"] = abs(hours - hour[i, j])
        b["platform"] = b.platform_type.astype(str) + "_" + b.platform_id
        b["O"], b["A"], b["E"], b["T"] = O[i, j], A[i, j], E[i, j], T[i, j]
        b["matched_products"] = np.isfinite(b.O) & np.isfinite(b.A) & b.offset_hours.le(3)
        b["matched_forecasts"] = np.isfinite(b["E"]) & np.isfinite(b["T"])
        pieces.append(b[["month", "row", "date", "day", "platform", "platform_type",
                         "km", "offset_hours", "source_index", "cell", "O", "A", "E", "T",
                         "matched_products", "matched_forecasts"]])
        monthly.append(dict(month=month, crop_records=n_records,
                            qc_metadata_records=int(sum(len(row[0]) for row in support)),
                            within_20km=len(b), has_depth_field=has_depth))
    ledger = pd.concat(pieces, ignore_index=True)
    keys = sorted(ledger.platform.unique(), key=lambda x: hashlib.sha256(x.encode()).hexdigest())
    hold = set(keys[::3])
    ledger["partition"] = np.select([
        ledger.platform.isin(hold) & ledger.date.dt.year.eq(2025),
        ~ledger.platform.isin(hold) & ledger.date.dt.year.lt(2025),
    ], ["held", "development"], default="out_of_split")
    strict = ledger[ledger.matched_products]
    all_four = strict[strict.matched_forecasts]
    candidates = (all_four.sort_values(["offset_hours", "km", "source_index", "row"], kind="stable")
                  .drop_duplicates(["platform", "day"])
                  .sort_values(["platform", "day"], kind="stable").reset_index(drop=True))
    for split, tag in (("held", "H"), ("development", "D"), ("out_of_split", "X")):
        ids = set(candidates.loc[candidates.partition.eq(split), "platform"])
        alias = {p: f"{tag}{i:02d}" for i, p in enumerate((p for p in keys if p in ids), 1)}
        mask = candidates.partition.eq(split)
        candidates.loc[mask, "alias"] = candidates.loc[mask, "platform"].map(alias)
    private.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    ledger.to_pickle(private / "ledger.pkl")
    candidates.to_pickle(private / "candidates.pkl")
    month_counts = pd.DataFrame(monthly).astype({"month": int}).set_index("month")
    for split in ("development", "held", "out_of_split"):
        for frame, name in ((strict, "strict_records"), (all_four, "four_way_records"),
                            (candidates, "platform_days")):
            month_counts[f"{split}_{name}"] = (
                frame.loc[frame.partition.eq(split)].groupby("month").size()
                .reindex(month_counts.index, fill_value=0))
    month_counts.to_csv(out / "monthly_flow.csv")
    phases = []
    for split in ("all", "development", "held", "out_of_split"):
        for name, frame in (("distance", ledger), ("two_products", strict),
                            ("two_products_two_forecasts", all_four),
                            ("one_reading_per_platform_day", candidates)):
            f = frame if split == "all" else frame[frame.partition.eq(split)]
            phases.append(dict(partition=split, gate=name, records=len(f),
                               days=f.day.nunique(), platforms=f.platform.nunique()))
    pd.DataFrame(phases).to_csv(out / "match_flow.csv", index=False)
    support_rows = []
    for sid, f in candidates.groupby("alias", sort=True):
        if sid.startswith("X"):
            continue
        support_rows.append(dict(platform=sid, partition=f.partition.iloc[0],
            type_code=int(f.platform_type.iloc[0]), candidates=len(f), cells=f.cell.nunique(),
            first_date=f.date.min().date(), last_date=f.date.max().date(),
            km_median=f.km.median(), km_max=f.km.max(),
            offset_minute_median=f.offset_hours.median() * 60,
            offset_minute_max=f.offset_hours.max() * 60, depth_metadata="absent",
            assimilation_exclusion="unverified"))
    pd.DataFrame(support_rows).to_csv(out / "platform_support.csv", index=False)
    return dict(hashes_verified=len(names), frozen_sha256=sha(root / LOCK),
                frozen_days_used=len(DATES), archive_cells=len(lat), rss_eligible_days=int(np.isfinite(A).any(axis=1).sum()),
                sst_member_opened=False, metadata_qualified_platforms=len(keys),
                metadata_held_platforms=len(hold), candidates_sha256=sha(private / "candidates.pkl"))


class Temperatures:
    """Read one target operand at a time from an allowed split in the verified archive."""

    def __init__(self, root, allowed_months):
        self.root = root
        self.allowed = set(allowed_months)
        self.values = {}

    def read(self, month, row):
        if month not in self.allowed:
            raise ValueError(f"Month {month} is sealed for this command")
        if month not in self.values:
            with np.load(self.root / f"raw/insitu/iquam-{month}.npz", allow_pickle=False) as f:
                self.values[month] = f["sst"]
        t = float(self.values[month][row]) - 273.15
        if not np.isfinite(t):
            raise ValueError("A frozen QC-qualified reading is not finite")
        return t

