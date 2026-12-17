# Phase 8 source data

| Input | Location and identity |
| --- | --- |
| Five annual Yellow–Bohai native NOAA files | `noaa/` and [NOAA_INPUTS.json](NOAA_INPUTS.json). Byte-identical to the five named entries in the independently timestamped Phase 7 rehearsal archive. Fresh NOAA PSL NCSS attempts timed out; verified cached originals contain the exact frozen grid. |
| Kuroshio and central Mediterranean annual files and wet mask | [Phase 7 OISST native archive](../../phase_07_robust_identifiability/source_data/README.md). Region-specific calibration and test windows use the frozen support from that package. |
| 651-cell proxy outcome and paired 30-day forecasts | [proxy_case.csv](proxy_case.csv), derived from [Phase 6A archived forecast fields](../../phase_06a_figure_upgrade/source_data/README.md) and the 2024 annual NOAA file. All scores are against a single historical product field. |
| 24 public Argo profiles | `argo/`. Original byte digests and official URLs are in [the profile audit](../results/argo_profile_audit.csv); input files were byte-matched to the Phase 6A provenance list. Retain QC flags, estimated uncertainties, pressure, temperatures and salinity reported by the provider. |
| In situ 49-reading experiment | [Integrated original branch](../../equal_observation_budget/README.md) contains the frozen protocol, released aggregate, record-level archive hashes and independent-replay receipt. The complete raw historical forecast file and matched candidate archive were absent from this workspace. |
| Generated versus measured outcomes | [Seeded outcomes and experiment logs](../results/). There are no simulated rows in the Argo or NOAA source directory. |
| Original forecast rehearsal and timestamps | [Phase 7 readiness](../../phase_07_robust_identifiability/PROSPECTIVE_READINESS.md). Only prior staging is inherited. |

The independent revision round found that the original climate-mean gap guide can use later days. The new historical-date-cutoff sensitivity preserves a separate [native July RSS subset](prior_date_proxy.csv) and [the source URL and full-file fingerprint](PRIOR_RSS_INPUT.json). It verifies the provider scene date, with first-publication time unknown.
