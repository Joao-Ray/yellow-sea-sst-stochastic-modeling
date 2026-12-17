"""Acquire native grids for the frozen Phase 8 shelf tests."""
import argparse
import importlib.util
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json

PHASE = Path(__file__).resolve().parents[1]
INHERITED = PHASE.parent / "phase_07_robust_identifiability/scripts/acquire_regions.py"
spec = importlib.util.spec_from_file_location("acquire", INHERITED)
provider = importlib.util.module_from_spec(spec)
spec.loader.exec_module(provider)

if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True, help="separate scratch directory for fresh downloads")
    out=cli.parse_args().output.resolve()
    if out.is_relative_to((PHASE/"source_data").resolve()):
        raise SystemExit("Preserve the signed-cache source data. Choose a separate output directory.")
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(provider.request, "yellow_bohai", year, (117.5,126.75,33.25,41), out)
                for year in (2019, 2020, 2021, 2024, 2025)]
        records = [job.result() for job in jobs]
    (out / "FRESH_NOAA_REQUESTS.json").write_text(json.dumps(records, indent=2)+"\n")
    print("NOAA native subsets", len(records))
