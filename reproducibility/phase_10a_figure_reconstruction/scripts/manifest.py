"""Describe and fingerprint every plotted source or analysis table."""
import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P10 = "../phase_10_integrated_manuscript/"
P6 = "../phase_06a_figure_upgrade/source_data/"
P7 = "../phase_07_robust_identifiability/source_data/"
P9 = "../phase_09_optimal_observation/phase_09c/"
H = "https://www.hycom.org/dataserver/gofs-3pt1/analysis"
O = "https://doi.org/10.25921/RE9P-PT57"
C = "https://doi.org/10.48670/moi-00021"
N = "https://www.naturalearthdata.com/about/terms-of-use/"

sources = [
    ["1", "shelf bathymetry/20,50,80 m isobaths", "source_data/etopo_shelf.npz", "1 arcmin", "117–128 E; 31–42 N", "https://doi.org/10.7289/V5C8276M", "NOAA ETOPO1, negative elevation only"],
    ["1,2,8", "shelf reference SST", "source_data/hycom_shelf_20240815.npz", "0.08° lon × 0.04° lat", "117–128 E; 31–42 N; 2024-08-15 00 UTC", H, "HYCOM model output, native wet mask"],
    ["8", "North Sea reference SST", "source_data/hycom_north_20240815.npz", "0.08° lon × 0.04° lat", "5 W–12 E; 50–61 N; 2024-08-15 00 UTC", H, "HYCOM model output, two native longitude requests"],
    ["1,7", "monthly surface SST, velocity, mlotst, depth temperature, salinity", "source_data/glorys_shelf_2024.npz", "1/12°; native 0.494 and 40.34 m levels", "117–128 E; 31–42 N; monthly 2024", C, "Copernicus Marine; unreadable sparse-store chunks retained as missing"],
    ["1–4,7,8", "shelf outline", "source_data/coast_shelf.geojson", "Natural Earth 1:10m scale (not 10 m)", "regional crop", N, "public domain"],
    ["8", "North Sea outline", "source_data/coast_north.geojson", "Natural Earth 1:10m scale (not 10 m)", "regional crop", N, "public domain"],
    ["1,3", "Yellow–Bohai assessment mask and old EOF control", P10+"source_data/Yellow.npz", "0.25°; n=651", "4 February 2025", O, "archived virtual sparse experiment"],
    ["2", "OSTIA reference SST", P6+"shelf_context.npz", "0.05°", "daily 15 August 2024", "https://doi.org/10.48670/moi-00168", "Copernicus OSTIA REP; panel arrays 0_x, 0_y, 0_value"],
    ["2,6", "OISST and frozen forecast archival data", P6+"archived_forecasts.npz", "0.25°; n=651", "daily 15 August 2024", O, "EOF–AR/ExtraTrees and signed errors, repository archive"],
    ["2", "nearest-native product comparison", "source_data/product_colocation.npz", "0.25° comparison centres", "same date; 624 fully paired cells", "scripts/figures.py", "daily analyses versus midnight snapshot; retain missing cells"],
    ["3,6", "EOF training and catalogue patterns", "source_data/frozen_shelf_2023.nc", "0.25°; 365 daily fields", "2023; signed Phase 7 copy", O, "2023 OISST exact archive subset"],
    ["3", "sparse EOF modes, target, chosen sites, coefficient model error", "source_data/eof_replay.npz", "0.25°; 24 readings per rank", "4 February 2025", "scripts/replay.py", "rank-five verified against Phase 10 array"],
    ["3,8", "archive regional measurement and score coverage", P10+"results/sparse.csv", "365 test days per study/rank", "2025, 2024 calibration", "Phase 10 sparse.py", "model-conditional simulated measurement designs and OISST evaluation"],
    ["4", "HYCOM native temperature, currents, and virtual paths", P10+"source_data/Shelf_08.npz", "HYCOM 0.08° × 0.04°; forecast 0.25°", "31 daily snapshots; 00 UTC", H, "Phase 10 path zero"],
    ["4", "remaining feasible marginal widths and scores", "source_data/mobile_Shelf.npz", "0.25°; 63 cells", "31 days of August 2024", "scripts/replay.py", "virtual path replay and contemporaneous certified bounds"],
    ["4,8", "regional daily mean scores, costs and widths", P10+"results/ocean_daily.csv", "32 paths/day/strategy; 63 or 64 cells", "August and first seven days of February 2024", "Phase 10 ocean.py", "model-output reference"],
    ["5", "Gaussian risk/expected operating probabilities and min cost", "source_data/gaussian_operating_curves.npz", "101 effects × 76 bias settings × 64 read counts", "fixed-sample mathematical model", "scripts/replay.py", "Gaussian equicorrelation; no interpolation or simulated truth"],
    ["5", "hindsight exact certificate costs", P9+"MINIMUM_COST_RESULTS.csv", "365 test days; 325 practical winners", "2025", "Phase 9C code/results", "scientific archive unchanged"],
    ["6", "catalogue budget probabilities, pointwise intervals", "source_data/budget_replay.csv", "5,000 matched paths, 4 policies, 2 offsets, 32 prefixes", "public-input calculation", "scripts/replay.py", "finite-state simulation"],
    ["6", "paid cost and outcome on each catalogue path", "source_data/catalogue_paths.csv.gz", "40,000 rows", "public-input calculation", "scripts/replay.py", "finite-state simulation"],
    ["6", "archive policy endpoint comparisons", P10+"results/catalogue.csv", "5,000 per policy/offset", "Phase 10 primary experiment", "Phase 10 catalogue.py", "frozen inputs distinguish this run from public-input replay"],
    ["6", "explicit endpoint comparison with archive", "source_data/catalogue_baseline_check.csv", "8 comparable scenarios", "public-input minus Phase 10", "scripts/replay.py", "preserve both endpoint versions"],
    ["6", "false declarations with alternate error laws", P10+"results/risk.csv", "5,000 draws per condition", "40-site stress simulator", "Phase 10 risk.py", "separate simulation from the 48-entry catalogue"],
    ["7", "potential temperature, practical salinity and TEOS-10 sigma0", P7+"glorys_teos10_section.csv", "1/12° horizontal; native depth to ~100 m", "35.5 N; 122.00 and 123.50 E; Feb/Aug 2024", C, "two prespecified geographic locations for display, reanalysis"],
    ["8", "Shelf and North Sea native 0.25° assessment points", P10+"source_data/Shelf.npz", "0.25°; 63 eligible cells", "4 February 2025", O, "archived forecast difference and selected 24 virtual sites"],
    ["8", "North Sea native 0.25° assessment points", P10+"source_data/NorthSeaWide.npz", "0.25°; 64 eligible cells", "4 February 2025", O, "archived forecast difference and selected 24 virtual sites"],
    ["8", "August virtual cost, constraints, decisions", P10+"results/ocean.csv", "32 × 31 path-days/strategy/tile in August", "2024", "Phase 10 ocean.py", "all August and February virtual trajectory-days abstained"],
]
with (ROOT/"FIGURE_DATA_MANIFEST.csv").open("w",newline="") as f:
    w=csv.writer(f, lineterminator="\n")
    w.writerow(["figure","quantity","path_from_phase_10a","native_support","domain_time","source","scope","sha256"])
    for figure,quantity,file,resolution,domain,source,scope in sources:
        w.writerow([figure,quantity,file,resolution,domain,source,scope,sha256((ROOT/file).read_bytes()).hexdigest()])
