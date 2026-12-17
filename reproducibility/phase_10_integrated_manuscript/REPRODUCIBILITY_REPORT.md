# Reproduction guide

Run from this directory in the Phase 10 branch. The baseline is 3a523d68f07b888e712f1fec25d7d9a467d304ca. The protocol was recorded locally and hashed before fitting. GitHub received the files after analysis. There was no third-party preregistration. The earlier forecast and domain inspections remain relevant.

## Table and figure audit

Run python scripts/risk.py to regenerate the synthetic sign sensitivity experiment without a data cache. Run python scripts/figures.py for all seven plates, retaining the parent Phase 9C minimum-cost file. With the nature-figure skill scripts directory available, set NATURE_SCRIPTS to that directory to enforce strict alignment. The style uses Matplotlib's Python backend. Run python scripts/verify.py with each of identification, risk, fairness, physics, independence and presentation. The last check expects rendered files and the archived audit logs. The supplementary equations are also available in editable Word and LaTeX.

## Input-dependent regeneration

The external cache is three levels above this directory. Put the historical fields.npz at that root. Its hash and the three North Sea OISST inputs are listed in logs/audit.txt. The latter are in cert6/NorthSeaWide2023.nc through 2025.nc. NOAA PSL annual daily high-resolution OISST at the 1–5° E, 55–59° N request extent supplies the extraction. Original frozen forecasts differ from training a new model. Set PHASE9_CACHE=../../../ when invoking scripts/catalogue.py. The catalogue construction reads only the deterministic setup from the pinned 9C script. Audit source code before using a modified parent.

Run scripts/download.py, scripts/chunks.py, scripts/weekly.py and scripts/winter.py only to restore missing ocean cache files. Prefer the exact successful URLs indicated in logs. Verify hashes first because providers can update archives or NetCDF metadata. The downloader scripts record successful and failed requests on stdout. Inputs live under ocean10. Run python scripts/ocean.py after restoring the exact successful subset to regenerate spatial arrays and grouped tables. The primary shelf August SST uses sst1.nc, sst8.nc, sst15.nc, sst22.nc and sst29.nc. Per-variable weekly data take precedence with a monthly fallback for missing chunks. Use the historical availability pattern to reproduce the same auxiliary readings. No gap filling in space or time is performed. The geographic coordinates, selected paths, reference temperatures and velocity vectors needed for figure regeneration are supplied in source_data.

Run python scripts/sparse.py, python scripts/stopping.py and python scripts/audit.py. Default seeds are explicit in each experiment. The post hoc stopping sensitivity uses the same noise as the main sparse estimator. The survey protocol contains the principal comparison. The 48-state test uses fresh seed 101095, the 40-site stress generator uses 100718 and the dynamic simulation uses 10668. Closed-form bounds fix the simulation threshold with no estimate from test paths. The synthetic comparison does not include a separate trained calibration simulator. Empirical score calibration uses observed 2024 archive residuals.

## Documents

Run python scripts/build.py with python-docx. Then compile MANUSCRIPT.tex and MATHEMATICAL_SUPPLEMENT.tex using Tectonic with the standard Computer Modern fonts. The Word and LaTeX layout engines paginate differently. Figure captions are in captions.txt. Computational dependencies include NumPy, SciPy, pandas, netCDF4, Matplotlib, Pillow and PyMuPDF. SHA256SUMS covers delivered files other than itself. The original raw forecast cache and instrument records are not included.
