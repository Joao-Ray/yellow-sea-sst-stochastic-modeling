# Forecast information and availability audit — 2026-11-06

This audit distinguishes algorithmic use of future values from data assimilation dependence and from actual operational availability. Inspecting date labels alone cannot establish real-time feasibility.

## Lead-by-lead rule

Here `t` is the forecast target date and `o=t-h` its nominal origin. The model consumes already-finalized daily fields on the dates below; their historical release timestamps are not archived.

| Lead h | Latest SST date | SST history | Latest forcing date | Latest forcing windows | Target | Actual availability evidence |
|---|---|---|---|---|---|---|
| 1 day | t−1 | o, o−1, o−7, o−30; trailing 7/30-day statistics through o | t−2 | trailing 1/7/30 days through o−1 | t | No issue-time vintage/release ledger; retrospective only |
| 7 days | t−7 | same relative history | t−8 | same relative history | t | No issue-time vintage/release ledger; retrospective only |
| 30 days | t−30 | same relative history | t−31 | same relative history | t | No issue-time vintage/release ledger; retrospective only |

For source EOF trees, input modal states are at o, o−1, o−6, o−13, plus the known target calendar (`src/models/spatial_benchmarks.py:148–171`). AR forecasts recurse from origin/earlier lags. A known date's sine/cosine or deterministic extrapolated trend is not a future ocean observation.

## Product construction is an additional information path

Huang et al. (2021), printed p. 2926 (PDF page 4), describes final-product AVHRR bias adjustment for 15 January 2020 using 15-day AVHRR and in-situ averages over 8–22 January, followed by EOT reconstruction and spatial interpolation ([official NOAA paper](https://repository.library.noaa.gov/view/noaa/33412/noaa_33412_DS1.pdf)). [NOAA C01606 metadata](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ncdc:C01606/html) describes a preliminary product after one day and a final product after two weeks.

Consequently, a final OISST field dated at nominal origin o can include information from after o in its bias-adjustment construction. A target at o+1 or o+7 can lie within that 15-day window; o+30 does not directly fall in the stated o±7 window, but the final field remains unavailable at o. This is a documented potential later-information path in the product, not proof that a particular study buoy observation entered that field or a quantified bias in model advantage. Under the provider's approximate final-release schedule, a field dated o would become available around o+14 days: about t+13, t+7 and t−16 for nominal leads 1, 7 and 30. These are implications of the published schedule, not verified release timestamps for each file. For h=30 the approximate final release occurs before the target, but the input was still unavailable at the declared origin; shifting the issue time changes the effective lead. No archived preliminary issue-time vintages were identified locally. The present one-day/seven-day gains must therefore be interpreted as retrospective archive scores. A time-shifted code test cannot remove this limitation.

## Code evidence and scope

| Component | What was checked | Location | Finding |
|---|---|---|---|
| SST/forcing feature shifts | Every lag and rolling statistic shifts backward from target | `src/models/process_transfer.py:39–71` | SST ≤o; reanalysis ≤o−1. `future_input_mutation.csv` is the separate executed direction check. |
| Regional model fitting and scaler | Mask on target dates, then means/std and labels computed only from masked training rows | `src/models/process_transfer.py:95–142` | Training targets stop 2019-12-31. |
| Hyperparameter choice | Source selection errors 2020-01-01–2021-12-31; selected at seven-day lead | `src/models/process_transfer.py:145–181`; `src/anomaly_transfer.py:82–129` | Source selection does not receive destination outcomes. Source model comparisons remain retrospective after earlier results were inspected. |
| Climatology and residual scale | Source and destination climate fits each restrict to local training years | `src/models/anomaly_transfer.py:52–70` | Anomaly transfer uses destination training information; it is not destination-data-free. |
| Spatial seasonal fit, EOF, AR | All fitted on train mask; selection after train, before test | `src/models/spatial.py:65–125` | No test rows in these coefficients/eigenvectors. Global model-design choices were exploratory. |
| Temporal interval calibration | Model training, method selection, and error calibration separately bounded | `src/validation.py:55–134` | Calibration uses 2022; 2026 targets not used by this function. |
| Earlier three folds | Calendar climatology and harmonic trend fit within each fold's training boundary | `src/evaluation/research_experiment.py:163–215`; `configs/research.json` | Forecast-sequence refit for all earlier folds is not covered by this audit's summary-score checks. |
| Fixed domain | First-day valid mask, fixed polygon membership | `src/data/research_series.py:43–67`; `src/process_transfer.py:141–196` | Full-record missingness does not select cells in research/publication pipelines. Fixed grids require finite input; no hidden fill. |
| Generic/pilot gap interpolation | Internal time interpolation can use an observation after the gap | `src/data/preprocess.py:103–113` | This utility is not causal in general. The main research path does not call it; recorded main research data have zero missing days. Do not generalize main-path leakage conclusions to arbitrary use of the pilot utility. |
| Actual products | Final/reprocessed OISST and reanalysis, downloaded retrospectively | Source provenance tables and official-document audit in sibling `../provenance/` | A one-day forcing lag is a date restriction, not a proven release lag. Revision/latency and OISST's analysis construction remain unaccounted for. |

## Interpretation for the manuscript

No test-target use was identified in the inspected model fit, scaler, EOF, or feature definitions. This is a bounded code finding, supported by the explicit executed mutation cases; it is not a proof of absence of every possible data leak. Product construction can use surrounding observations, and finalized daily OISST may not have existed at nominal forecast issue time. Therefore the experiments establish retrospective predictive comparisons conditional on available finalized products, not forecasts demonstrated feasible in real time. Buoy dependence with the analysis is a separate unresolved observation-lineage question, not by itself evidence of algorithmic future-target leakage.

To make an operational claim, archive issue timestamps and product vintages, define a feasible issue hour/latency for every predictor, and rerun model comparisons and coverage under those rules. No such live experiment was executed in this audit.
