# Yellow Sea SST Stochastic Modeling

> 2026-11-06 evidence audit: this is a retrospective SST archive study and remains a research draft. Data independence, issue-time availability and numerical reconstruction are explicitly bounded. [Read the current audit and revised manuscript guide](docs/audit_2026-11-06/AUDIT_REPORT_zh.md).

## Latest support check — 30 October 2026

The [buoy robustness analysis](docs/BUOY_ROBUSTNESS_zh.md) reproduces every prior
buoy daily score and retains all single-platform/whole-type exclusions. The source
thirty-day ExtraTrees gain remains positive; destination complex transfer remains
worse than grid anomaly decay. Three destination nighttime platforms contribute
68.03% of score weight, so date and raw-record counts alone overstate sampling diversity.
This retrospective check changes no frozen forecasts or primary inference.
With all original phases available, run `python -m src.buoy_robustness`, then
`python -m src.publication_delivery`.

## English research manuscript and three-year verification

The current scientific draft is [the English manuscript](paper/submission/manuscript_en.md),
with [supplementary information](paper/submission/supplement_en.md) and a
[Chinese assessment of the CAS Zone 1 objective](docs/PUBLICATION_UPGRADE_zh.md).
It studies how SST forecast skill changes with spatial aggregation, lead time
and verification source. Original frozen results are preserved.

The initial retrospective extension adds training-only weighted EOF–AR spatial
increments, grid-specific persistence, exact matched-loss accounting, seasonal
interval scores and paired block/multiplicity diagnostics. A subsequent public
forecast lock precedes acquisition of all 1,096 AMSR2 dates in 2023–2025 and
adds coupled VAR and nonlinear ExtraTrees controls. A separate frozen protocol
defines three-year iQuam buoy point matching. Prior OISST and 2026 AMSR2 outcomes
were already viewed; calibration, quality-control references and possible in situ
assimilation overlap limit independence. No journal-tier achievement is claimed.

After reproducing the historical and frozen validation workflows below, run:

```bash
python -m src.publication
```

For the later three-year extension, preserve the original locks and use:

```bash
# Reconstruct missing forecast/model archives from the unchanged upstream caches.
# The reconstruction directory must be new/empty; installation requires exact hashes.
python -m src.confirmation_rebuild --install-exact
python -m src.confirmation acquire --workers 4
python -m src.confirmation_evaluation
python -m src.insitu acquire --workers 3
python -m src.insitu evaluate
python -m src.publication_delivery
```

The source URLs, forecast hashes and nine-comparison primary family are fixed in
`paper/confirmation/frozen_protocol.json`; buoy sources and matching rules are in
`paper/insitu/frozen_protocol.json`. Reviewed tables and acquisition/replication
audits appear in each stage's `results/` directory. Integrated editable English
documents and self-contained HTML are assembled in `data/processed/submission/`.
The initial retrospective tables remain separate from the new locked comparisons.

The complete existing NOAA/AMSR2 caches are required. The extension checks
their hashes and does not download additional observational files. Outputs
include self-contained English HTML, editable Markdown, CSV diagnostics,
model parameters, 300 dpi PNG and SVG figures in `data/processed/publication/`.
Reviewed aggregate outputs are in `paper/submission/`; daily outputs and raw
provider data remain local. See `paper/submission/README.md` for the evidence
chronology and remaining submission requirements.

A reproducible research project for studying Yellow Sea sea-surface-temperature
(SST) anomalies with stochastic-process and statistical-learning methods.

## Research question

How predictable are daily Yellow Sea SST anomalies from their own temporal
history, and which stochastic or statistical models describe their persistence,
variability, and forecast uncertainty without overstating the available
evidence?

The complete exploratory study includes climatology, persistence, AR(1)/AR(p),
harmonic seasonality, training-only linear trend, standardized ridge regression,
separate model selection and interval calibration, and an offline synthetic demo.
Official polygon masking, three regional definitions, three disjoint test periods,
paired calendar-block skill intervals, and residual diagnostics are implemented.
The IHO Yellow Sea definition used here includes Bohai; the extension is
retrospective exploration after the initial pilot test was viewed. See the
[completion notes](docs/COMPLETION_zh.md), [manuscript](paper/manuscript_zh.md),
[Chinese quick start](docs/QUICKSTART_zh.md) and
[validation protocol](docs/VALIDATION.md).

## Data source

The project uses the NOAA/NCEI 1/4-degree Daily Optimum Interpolation Sea
Surface Temperature (OISST), Version 2.1 collection (legacy AVHRR directory name). NOAA describes it
as a global Level-4 analysis combining satellite and in-situ observations on a
0.25-degree grid. Since October 2021 its inputs include ACSPO AVHRR and VIIRS; April 2023 introduced monthly ship-bias adjustment. The record begins in September 1981. Final files replace
near-real-time preliminary files after NOAA's production delay.

- Dataset DOI: [10.25921/RE9P-PT57](https://doi.org/10.25921/RE9P-PT57)
- [NOAA/NCEI OISST v2.1 product page](https://www.ncei.noaa.gov/products/optimum-interpolation-sst)
- [NOAA/NCEI THREDDS catalog](https://www.ncei.noaa.gov/thredds/catalog/OisstBase/NetCDF/V2.1/AVHRR/catalog.html)
- Reynolds et al. (2007), [Daily High-Resolution-Blended Analyses for Sea Surface Temperature](https://doi.org/10.1175/2007JCLI1824.1)
- Banzon et al. (2016), [A long-term record of blended satellite and in situ sea-surface temperature for climate monitoring, modeling and environmental studies](https://doi.org/10.5194/essd-8-165-2016)
- Huang et al. (2021), [Improvements of the Daily Optimum Interpolation Sea Surface Temperature (DOISST) Version 2.1](https://doi.org/10.1175/JCLI-D-20-0166.1)

Downloaded NOAA files and all derived data are excluded from version control.
Users must comply with NOAA's terms and cite the dataset in resulting work.

## Project structure

```text
data/                    Local-only raw and processed data
src/data/                Downloading and preprocessing modules
src/models/              Persistence, AR/OU, harmonics/trend, ridge regression
src/evaluation/          Time splits, common-support scores, reports
src/demo.py              Offline synthetic NetCDF-to-report workflow
src/pilot.py             Frozen observational pilot and provenance
src/research.py          Complete study, separated calibration, manuscript
configs/pilot.json       Dates, region, candidate orders, bootstrap design
configs/research.json    Complete exploratory extension design
docs/                    Quick start and validation protocol
notebooks/               Reproducible exploration notebooks
tests/                   Unit tests for core transformations
paper/                   Complete Chinese draft and generated aggregate figures
```

## Reproduction

Python 3.11 is recommended. Commands below are run from the repository root.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Reproduce the complete observational study

```bash
python -m src.research
```

This acquires 2010–2025 monthly subsets for 31–42 N, 117–128 E (about 47.7 MiB)
and the official Marine Regions IHO Yellow Sea polygon (about 1 MiB). Cached
files and boundary checksums are validated before reuse. The main polygon
includes Bohai; the original rectangle and an eroded-polygon interior are
prespecified sensitivity domains. The land mask is fixed using the first day.

For each domain, training, model selection, calibration and testing are
chronologically separated. Tests cover 2017–2019, 2020–2022 and 2023–2025.
Eight comparison models and 1/7/30-day horizons produce 216 score rows, with
15/30/60-day block sensitivity, Gaussian/empirical interval coverage and widths,
yearly errors, and training residual diagnostics. The extension is exploratory;
it does not create an untouched confirmatory holdout.

Open `data/processed/research/完整研究报告.html` for a standalone Chinese report
with embedded figures, or edit its Markdown counterpart. `manuscript_zh.md`
is generated from the same results; the reviewed draft and figures are in
`paper/`. Protocol, config, raw-acquisition hashes, parameters, every forecast,
quality/mask tables and output checksums are retained locally. Changed configs
require a fresh output directory to preserve the previous design.

### Run the complete workflow without downloading data

```bash
python -m src.demo
```

This creates a ten-year **synthetic** SST grid with land cells and short/long
gaps, preprocesses it, and evaluates 1-, 7-, and 30-day forecasts. Read
`data/processed/demo/summary.md` and `overview.png`. All outputs clearly identify
the synthetic source and are excluded from Git. They are software validation,
not Yellow Sea observations or paper results.

### Acquire multi-year regional NOAA data

For multi-year records, prefer the official NOAA PSL regional service:

```bash
python -m src.data.download_psl \
  --start-date 2010-01-01 --end-date 2025-12-31 \
  --output-dir data/raw/psl-pilot
```

This downloads monthly SST subsets instead of global daily files. Every file
has a request URL, product/version note, dates, coordinates and SHA-256 sidecar;
cached files are verified before reuse. The downloader crops service padding
and checks every requested date. Up to three HTTP requests overlap, while
NetCDF access is serialized because the backend is not thread-safe.
Recent data less than 16 days old are rejected to avoid the provisional period.

The [NOAA PSL catalog](https://psl.noaa.gov/thredds/catalog/Datasets/noaa.oisst.v2.highres/catalog.html)
provides the [official subset service](https://psl.noaa.gov/thredds/ncss/grid/Datasets/noaa.oisst.v2.highres/sst.day.mean.2022.nc/dataset.html).
Historical files before 2016 retain OISST v2 metadata; NOAA NCEI states their
SST values are unchanged in v2.1. The distinction is preserved in provenance.
Files from 2016 onward must identify v2.1. Acknowledge NOAA PSL in uses of its
served data, alongside the dataset citation above.

### Run the frozen observational pilot

```bash
python -m src.pilot
```

The design in `configs/pilot.json` is saved before acquisition/evaluation:
2010–2019 training, 2020–2022 validation, 2023–2025 test; candidate AR orders
1/3/7/14 selected on validation 7-day RMSE; 1/7/30-day test forecasts; 500 paired
circular calendar-block bootstrap replicates with blocks of at least 30 days.
Parameters stay fitted to training observations. The selected-model validation
score is selection-biased and is reported separately from test results.

Read `data/processed/pilot/报告_zh.md` or `summary.md`. Outputs include raw regional
CSV, input/acquisition checksums, runtime versions, parameter files, error/skill
tables, residual correlations, Q–Q and coverage plots. Skill intervals rely on
approximate stationarity and block length; no final marine-boundary or
cross-period superiority claim is made. This is an exploratory bounding-box
pilot, not a pre-registered final study.

### Small check using NCEI global daily files

Download a week of final files first. Full decades of global daily files require
many gigabytes, so choose and budget a longer study period deliberately:

```bash
python -m src.data.download_oisst \
  --start-date 2022-01-01 \
  --end-date 2022-01-07 \
  --output-dir data/raw/oisst
```

Preprocess this small check using the default bounding box (31-39 degrees
north, 117-127 degrees east) and a month climatology within the downloaded week:

```bash
python -m src.data.preprocess \
  --input-dir data/raw/oisst \
  --output-file data/processed/yellow_sea_sst_daily.csv \
  --lat-min 31 --lat-max 39 --lon-min 117 --lon-max 127 \
  --climatology month \
  --climatology-start 2022-01-01 --climatology-end 2022-01-07
```

The week-long check validates downloading and preprocessing only. Its seasonal
cycle is not suitable for forecasting. Coverage is measured against cells with
any valid SST in the input record, excluding permanent land. This empirical
mask is not an exact geographical Yellow Sea boundary; the default rectangle
also contains adjacent seas. Short internal gaps are filled only when the
**whole** gap is within the configured limit. Raw values remain in
`sst_observed_celsius`; a metadata JSON accompanies the CSV.

For exploratory analysis, launch `jupyter lab` and run
`notebooks/01_explore_yellow_sea_sst.ipynb`. The notebook expects the processed
CSV above and deliberately contains no stored outputs.

### Run a chronological forecasting experiment

After acquiring a deliberately chosen multi-year record and preprocessing it,
use explicit training/validation cutoffs. For an example **1991–2025 input
record** (not included), run:

```bash
python -m src.evaluation.experiment \
  --input-file data/processed/yellow_sea_sst_daily.csv \
  --output-dir data/processed/experiment \
  --train-end 2010-12-31 --validation-end 2015-12-31 \
  --horizons 1 7 30
```

This recomputes climatology from training observations, ignores input anomaly
columns, and excludes interpolated values from fitting, origins, and targets.
Training parameters stay frozen; each forecast uses the observed value at its
origin, without observing intermediate future days. Validation and test scores
are separate, and all compared models use the same eligible dates per horizon.
No model selection or significance claim is made. Reports include conditional
AR(1) Gaussian intervals and empirical coverage, plus limitations.

The stationary OU process is the exact interpretation of the AR(1) transition
when `0 < phi < 1`; its parameters and half-life appear in `parameters.json`.
It has the same forecasts as AR(1) and is not counted as an independent model.

The original Phase 1 persistence command remains available for an exploratory
diagnostic. Its supplied anomaly series may have used a reference period
overlapping the test segment; use the Phase 2 experiment for comparisons:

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

## Current status

**Complete exploratory research version.** All nine domain/period backtests,
reports, five aggregate figures, manuscript draft, and 70 tests completed
locally. The original pilot remains preserved: its AR(1) did not beat anomaly
persistence in the original test segment. The extension shows period-dependent
improvement for harmonic/trend/ridge models and explicit calibration limits;
see [project status](docs/PROJECT_STATUS.md) for actual numbers.

This version is ready for scientific/code review and reproducible use. New
unviewed periods, spatial models, alternative marine conventions, or publication
submission are future research decisions. Downloaded/derived observations stay
local. Source, documentation, the manuscript draft, aggregate score tables and
generated figures are versioned.

## Frozen 2026 temporal validation and revised manuscript

The design and fitted parameters were committed before acquiring January-August
2026 targets. Reproduce after the historical study with:

```bash
python -m src.validation evaluate
```

Only the previously selected methods and anomaly persistence are scored.
1/7/30-day skill is 21.1%/2.4%/-16.2%; 7/30-day skill intervals include zero.
This same-product temporal check does not establish universal long-range skill
or replace independent observations. An integrated revised manuscript, six
scientific figures, standalone HTML and audited outputs are generated.

See [protocol and reproduction](docs/TEMPORAL_VALIDATION_zh.md),
[published validation](paper/validation/README.md), and
[revised Chinese manuscript](paper/manuscript_zh.md).

## Independent AMSR2 instrument check

After the research and temporal-validation commands, run `python -m src.independent`.
A protocol publicly frozen before new AMSR2 target acquisition evaluates origin-only
spatial projections against matched observed offshore cells. Ascending/descending
passes, raw grid persistence, daily coverage, product differences and paired
30/60-day daily-loss intervals are retained. No external observations retune models.

1 天 RMSE 2.1108℃、技能 0.4%、有效日 225；7 天 RMSE 2.2264℃、技能 1.1%、有效日 225；30 天 RMSE 2.3533℃、技能 0.7%、有效日 225。

三个步长的30天块技能区间均跨零，独立观测未确认稳定预测优势。完成的是独立仪器来源的离岸格点验证。AMSR2 漂移校准存在 Reynolds SST 共同参考，不能声称完全统计独立；缺测岸区与全海域均值未获得直接外部真值。

See [independent validation](docs/INDEPENDENT_VALIDATION_zh.md),
[public results and audited sources](paper/independent/README.md), and the
[integrated seven-figure manuscript](paper/manuscript_zh.md).


## 2026-10-16: past-forcing information and adjacent-shelf transfer

The new retrospective extension uses 128 audited NCEP/NCAR R1 variable/year
subsets (eight fields, 2010–2025) and a fixed, non-overlapping northern Eastern
China Sea destination of 230 ocean cells within the existing OISST box. This is
not full Eastern China Sea validation. The chosen reanalysis ended on 17 March
2026, so complete-year forcing comparisons stop in 2025; no missing 2026 weather
is filled or replaced. SST-only January–August 2026 transfer remains separate.

```bash
python -m src.process_transfer prepare
python -m src.process_transfer acquire --workers 3
python -m src.process_transfer evaluate
python -m src.process_external
python -m src.process_alignment
python -m src.process_transfer deliver
python -m src.publication_delivery
```

Every family/group/horizon is retained. Source 2020–2021 seven-day errors select
hyperparameters; all coefficients and scaling use 2010–2019 targets only. Direct
transfer copies the source fit unchanged; destination-local references use the
same source-selected hyperparameters. All forcing windows end by origin minus
one day. The new 36-contrast block/Holm analysis is exploratory; additional
matched-satellite scores are descriptive. Past reanalysis is not an operational
weather forecast, an independent heat-flux observation or a causal heat budget.

[Design and complete reviewed results](paper/process_transfer/README.md),
[integrated English manuscript](paper/submission/manuscript_en.md), and
[remaining evidence gaps for the CAS Zone 1 objective](docs/PUBLICATION_UPGRADE_zh.md).


### Expanded source grids and climatology-assisted transfer (16 October 2026)

The retrospective sensitivity retains raw and training-seasonal-anomaly representations,
all groups/leads and both periods. Source-only selection uses expanded ridge/tree grids.
Training-only climatology and local/source AR(1) controls test whether complexity helps:
three-year thirty-day anomaly-transfer RMSE is about 0.841°C, matched by source AR(1)
at 0.839°C; partial 2026 destination scores favour climatology alone at that lead.
Destination training climatology/scales require local history. These are neither zero-shot
results nor a new independent-instrument confirmation. No new p values are added.

[Design and reviewed results](paper/anomaly_transfer/README.md) ·
[Chinese findings and reproduction](docs/ANOMALY_TRANSFER_zh.md).
The integrated paper now has seven main figures and eight main tables; supplementary
information has nine figures and seventeen tables. Original frozen evidence is preserved.


### Destination instrument verification (26 October 2026)

A public pre-scoring lock fixes thirteen methods, source versions, forecasts and
an eighteen-comparison family before evaluating the destination subset of existing
AMSR2/iQuam caches. Three-year nighttime support includes 896 satellite dates and
1,051 buoy dates. At thirty days the fixed grid anomaly-decay reference has lower
satellite and buoy RMSE than the regional anomaly-transfer models. All results,
negative gains, coverage and multiplicity adjustments are retained.

[Protocol and complete results](paper/destination_validation/README.md) ·
[Chinese findings and audit](docs/DESTINATION_VALIDATION_zh.md).
The integrated paper has eight main and ten supplementary figures, nine main and
nineteen supplementary tables. This conditional geographical extension uses already
acquired files and does not establish a new blind holdout or independent latent truth.
