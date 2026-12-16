# Reproduction guide

Use a fresh checkout of the Phase 4 branch. Work from reproducibility/phase_04_validation under Python 3.12.16 on arm64. Package versions are in configs/requirements.txt. The report used the bundled Python interpreter for ReportLab with PyMuPDF on its import path. Tectonic compiled the theory. Use a separate working cache outside the checkout. Keep historical outputs before regeneration. PDF metadata, dependency versions and runtimes may change.

## Offline checks and synthetic experiments

~~~sh
export PYTHONPATH="$PWD/../.."
export W="$(mktemp -d)"
export MPLCONFIGDIR="$W/mpl" OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c configs/freeze.sha256
python scripts/baseline.py
python -m pytest -q tests
(cd ../.. && python -m pytest -q tests reproducibility/phase_03_empirical/scripts/test_empirical.py)
python scripts/sim.py --smoke
python scripts/sim.py
tectonic ADVANCED_THEORY.tex
python scripts/report.py
~~~

Use --resume only with untouched code and its own design cache. Seed 41602 plus zero-based scenario index, batches of 100. Read the literal scenario id null with keep_default_na=False. Rates and summaries are deterministic for the stated environment except timing columns. The historical replay uses 9503 for calibration, 41602 for transfer and circular blocks. No tree deserialization.

## Data-dependent commands

Set DATA to the private historical data directory with raw/confirmation, raw/insitu, raw/research and processed/{confirmation,destination_validation}. Compare logs/archive.csv with the original files. An independent reader without the historical archive cannot reconstruct its locked predictions from this branch alone. The upstream scope and terms are in Phase 3 configs/catalog.csv. Do not substitute refitted objects. Run in an isolated copy as download logs append and calculated tables are refreshed.

~~~sh
python scripts/recovery.py
python scripts/probes.py
python scripts/acquire.py climate
python scripts/retry.py
python scripts/acquire.py marine
python scripts/depth.py
python scripts/tiles.py
python scripts/transfer.py
python scripts/diagnose.py
python scripts/figures.py
python scripts/report.py
~~~

Optional access.py records the public catalogue attempts. The access, probe, climate, retry, marine, layers and tiles JSONL logs give exact URLs, response dates, errors and hashes. Check cached content before reuse. Climate years 1996–2003 initially timed out and were recovered. Three OSTIA and two depth chunks failed during the layers pass. Missing cells are excluded. The original surface downloads and depth extension have different coverage. Inherited historical monthly source inputs are the 2019–21 NOAA PSL 44×44 subsets. See logs/source.csv. The Pacific tile is in 0–360 longitude. Historical per-platform data and downloaded fields stay private.

Data credits include NOAA OISST v2.1 (10.25921/RE9P-PT57), Remote Sensing Systems AMSR2 v8.2, NOAA iQuam and modified Copernicus Marine Service information from GLORYS12 (10.48670/moi-00021) and OSTIA REP (10.48670/moi-00168). Natural Earth 1:10m land outlines. See Phase 3 catalog and provider terms. The plate layout takes inspiration from the [JAMES study](https://doi.org/10.1029/2025MS005424), without copying fields. RAW, model binaries and credentials are excluded.

## Implementation issues

The first Python cache install was denied, followed by a separate local dependency installation. Missing pygments blocked the first test discovery. The initial simulation smoke run collided with pandas method names and was replaced by named attributes before scoring. The transfer script initially used a seven-year Boolean index on three years of source data. The index now matches the supplied array. Neither failure produced scored results. Historical nearest-neighbour sensitivity is retained. Undefined product gaps in empty strata remain blank. TeX fonts required retrieval. The first plot refresh had a shell editing error and an isolated import error. G was regenerated after restoring the script path. Poppler reported font configuration warnings. PyMuPDF was used to check page rendering and text extent. The initial HTTPS push failed authentication. GitHub connector publication uses verified Git tree hashes for each stage, so author metadata, timestamps and commit IDs differ from the local chain. Local protocol commits record order, not an externally timestamped preregistration.
