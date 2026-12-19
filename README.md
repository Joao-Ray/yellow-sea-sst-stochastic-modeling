# Yellow Sea SST Stochastic Modeling

This project studies daily sea surface temperature (SST) forecasts in the Yellow–Bohai Sea and asks when a ranking is supported under observation error, incomplete spatial coverage and temporal dependence.

## Phase 29 · 渤海春季海温记忆对持续性预报技巧空间排序的影响

[最新版 Word](reproducibility/phase_29_bohai_skill/revision_02/Bohai_Final.docx) · [最新版 PDF](reproducibility/phase_29_bohai_skill/revision_02/Bohai_Final.pdf) · [507号与586号格点诊断](reproducibility/phase_29_bohai_skill/revision_02/README.md)

[上一版 Word](reproducibility/phase_29_bohai_skill/revision_01/Bohai_Revised.docx) · [PDF](reproducibility/phase_29_bohai_skill/revision_01/Bohai_Revised.pdf) · [图件、代码与修改清单](reproducibility/phase_29_bohai_skill/revision_01/README.md)

## Phase 20 research draft

*Joint calibration dependence can make sequential ocean forecast decisions unattainable*

[Revised manuscript](reproducibility/phase_20_independent_instrument_validation/main.pdf) · [Six figures](reproducibility/phase_20_independent_instrument_validation/Figures.pdf) · [Mathematical supplement](reproducibility/phase_20_independent_instrument_validation/supplement.pdf) · [中文总结](reproducibility/phase_20_independent_instrument_validation/EXECUTIVE_SUMMARY_CN.md) · [Figure source bundle](reproducibility/phase_20_independent_instrument_validation/SST-Phase20-Figure-Source.zip)

The new figures distinguish theoretical bounds, a proposed calibration experiment and a retrospective float analysis. Independent instrument validation remains open.

## Phase 5 manuscript and results

*When Can We Trust Ocean Forecast Rankings? Evidence from Multi-source Observations, Statistical Dependence and Geographic Transfer*

[Manuscript PDF](reproducibility/phase_05_manuscript/Manuscript.pdf) · [Editable Word](reproducibility/phase_05_manuscript/Manuscript.docx) · [Supplement](reproducibility/phase_05_manuscript/Supplement.pdf) · [中文总结](reproducibility/phase_05_manuscript/SUMMARY_ZH.md)

[Results and code](reproducibility/phase_05_manuscript/) · [Figures in PDF, SVG and 600 dpi PNG](reproducibility/phase_05_manuscript/figures/) · [Figure arrays and credits](reproducibility/phase_05_manuscript/source_data/) · [Evidence matrix](reproducibility/phase_05_manuscript/EVIDENCE_MATRIX.csv)

The Phase 5 experiments are retrospective. On 1,002 common nighttime dates, the archived ExtraTrees forecasts reduced RMSE against nighttime AMSR2 by 0.262% relative to EOF–AR, with paired HAC p = 0.902. On the held-platform sample, the 3.066 °C inter-product RMS distance exceeded the sum of the two error limits, 2.401 °C. The report also records the effects of daily dependence, geographic transfer and interval recalibration, including failures and abstentions.

## Research record

| Phase | Research record |
| --- | --- |
| [1 · Asset audit](reproducibility/phase_01_audit/) | Historical inputs and forecasts, replay checks and limitations |
| [2 · Theory](reproducibility/phase_02_theory/) | Partial-identification geometry, proofs, and exploratory tests |
| [3 · Empirical analysis](reproducibility/phase_03_empirical/) | Station holdouts, multivariate error limits, missing support and the frozen prospective protocol |
| [4 · Validation](reproducibility/phase_04_validation/) | Frozen forecast validation, monthly simulations, native-grid diagnostics and two geographic case studies |
| [5 · Manuscript](reproducibility/phase_05_manuscript/) | Daily simulations, common regional comparisons, statistical proof appendix, nine figures and twelve internal review passes |
| [6 · Plan](reproducibility/phase_05_manuscript/PHASE_06_PLAN.md) | Prospective forecast vintages, independent reference measurements and further validation |

The [historical December 2026 draft transcription](paper/README.md) is available for provenance. The [Phase 5 supplement](reproducibility/phase_05_manuscript/Supplement.pdf) records the unresolved limits on station calibration, historical issue times, and mixed-layer budget closure.

## Data and reproduction

The [Phase 5 inventory](reproducibility/phase_05_manuscript/DATA_MANIFEST.csv) records source endpoints and hashes. The [figure-data guide](reproducibility/phase_05_manuscript/source_data/README.md) describes the published plotting arrays, their checksums, and provider attribution. Full reconstruction also requires provider inputs and access to the historical forecast archive. The [Phase 4 reproducibility report](reproducibility/phase_04_validation/REPRODUCIBILITY_REPORT.md) describes the required inputs.

### NOAA OISST source

The project uses the NOAA/NCEI 1/4-degree Daily Optimum Interpolation Sea
Surface Temperature (OISST), Version 2.1, AVHRR-only product. NOAA describes it
as a global Level-4 analysis combining satellite and in-situ observations on a
0.25-degree grid. The record begins in September 1981. Final files replace
near-real-time preliminary files after NOAA's production delay.

- Dataset DOI: [10.25921/RE9P-PT57](https://doi.org/10.25921/RE9P-PT57)
- [NOAA/NCEI OISST v2.1 product page](https://www.ncei.noaa.gov/products/optimum-interpolation-sst)
- [NOAA/NCEI THREDDS catalog](https://www.ncei.noaa.gov/thredds/catalog/OisstBase/NetCDF/V2.1/AVHRR/catalog.html)
- Reynolds et al. (2007), [Daily High-Resolution-Blended Analyses for Sea Surface Temperature](https://doi.org/10.1175/2007JCLI1824.1)
- Banzon et al. (2016), [A long-term record of blended satellite and in situ sea-surface temperature for climate monitoring, modeling and environmental studies](https://doi.org/10.5194/essd-8-165-2016)
- Huang et al. (2021), [Improvements of the Daily Optimum Interpolation Sea Surface Temperature (DOISST) Version 2.1](https://doi.org/10.1175/JCLI-D-20-0166.1)

Raw provider downloads and serialized models are excluded from version control. Reuse the published plotting data under the [applicable provider terms](reproducibility/phase_05_manuscript/source_data/README.md).

## Project structure

```text
data/                    Local-only raw and processed data
src/data/                Downloading and preprocessing modules
src/models/              Forecast baselines (Phase 1: persistence only)
src/evaluation/          Forecast metrics
notebooks/               Reproducible exploration notebooks
tests/                   Unit tests for core transformations
paper/                   Historical manuscript and provenance notes
reproducibility/         Research phases, reports, results and figure data
```

## Original persistence baseline

Python 3.11 is recommended. Commands below are run from the repository root.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Download a date range of final OISST v2.1 daily files (example dates only;
choose the study period deliberately):

```bash
python -m src.data.download_oisst \
  --start-date 1982-01-01 \
  --end-date 2025-12-31 \
  --output-dir data/raw/oisst
```

Preprocess the files using the default Yellow Sea bounding box (31-39 degrees
north, 117-127 degrees east) and a day-of-year climatology:

```bash
python -m src.data.preprocess \
  --input-dir data/raw/oisst \
  --output-file data/processed/yellow_sea_sst_daily.csv \
  --lat-min 31 --lat-max 39 --lon-min 117 --lon-max 127 \
  --climatology dayofyear
```

Then launch `jupyter lab` and run
`notebooks/01_explore_yellow_sea_sst.ipynb`. The notebook expects the processed
CSV above and deliberately contains no stored outputs.

Create persistence-baseline predictions and metrics only after preprocessing:

```bash
python -m src.models.persistence \
  --input-file data/processed/yellow_sea_sst_daily.csv \
  --predictions-file data/processed/persistence_predictions.csv \
  --metrics-file data/processed/persistence_metrics.json
```

Run the test suite without downloading NOAA data:

```bash
python -m pytest
```
