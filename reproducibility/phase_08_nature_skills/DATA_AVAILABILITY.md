# Data and code availability

The archived inputs, evaluation support, derived figure data and plotting code are preserved in the full immutable Phase 7 checkout. The redrawn figures reuse its Phase 6A and Phase 7 plotting constructors. The checked release preserves the exact bytes of previously published phase folders. [Phase 7 commit and package](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/tree/0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6/reproducibility/phase_07_robust_identifiability)

| Resource | Access route and provenance |
| --- | --- |
| Regional OISST v2.1 | 17 original NOAA PSL NetCDF subsets under Phase 7 `source_data/noaa_oisst_ncss/`. Provider URLs, SHA-256 fingerprints and bytes in `source_data/REGIONAL_INPUTS.json`. Cell support and daily model loss are published as CSV. [NOAA v2.1 dataset](https://doi.org/10.25921/RE9P-PT57) |
| Shelf map fields, sampling, forecast contrasts and inference | Phase 6A `source_data/` holds native sampled arrays and plot tables, with provider and dataset revision details in its source-data index. [Phase 6A source](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/tree/d395a45f3bcc0c6f23b38b7a063f2d65acb80931/reproducibility/phase_06a_figure_upgrade/source_data) |
| GLORYS12 and TEOS-10 density | Versioned salinity chunks and coordinates are in `GLORYS_SALINITY_INPUTS.json`. `glorys_teos10_section.csv` records the native depth and longitude grid. Provider reuse follows Copernicus Marine terms. [GLORYS12 global physics reanalysis](https://doi.org/10.48670/moi-00021) · [TEOS-10](https://doi.org/10.25607/OBP-1338) |
| Monthly heat, simulation, extreme-event and transfer diagnostics | Phase 6 and 7 result tables and the synthetic geometry are identified by path in the Phase 7 README and claim–evidence matrix. Synthetic records are identified as simulation. [Phase 7 source data](../phase_07_robust_identifiability/source_data/README.md) |
| Candidate April 2023 cruise | Provider and DataCite metadata were retrievable. The provider returned HTTP 403 on the workbook during Phase 7. Workbooks were unavailable for row-level verification and did not enter model evaluation. [Publisher dataset](https://doi.org/10.17632/nnr7xnfybc.1) |
| Staging | Original NOAA inputs and receipt bytes remain in the Phase 7 rehearsal directory. The Phase 8 JSON view has different bytes and is unsigned. [Staging and receipt scope](../phase_07_robust_identifiability/PROSPECTIVE_READINESS.md) · [Audit](review/SYNTHESIS.md) |

## Repository and citation actions

The release links give durable Git commit identifiers. A separate immutable archive DOI for the whole research release has yet to be minted. Third-party source terms apply to the originally distributed inputs. An academic-search API account and field permissions require their respective authorized owners.

## 中文核对

需确认正式投稿时的长期存档 DOI，以及拟纳入独立检验的站位时空覆盖、质控记录和各产品对观测的使用关系。
