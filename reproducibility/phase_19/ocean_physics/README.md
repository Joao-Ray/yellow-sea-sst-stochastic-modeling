# How much unmodelled change do observed temperature and salinity require?

## Data availability and provenance

Run `python ocean_physics/exchange.py` from Phase 19 with NumPy and SciPy. The script checks both binary input SHA-256 values before processing. All outputs are historical exploratory diagnostics. Nothing here updates or tests the 2027 gate.

* Argo (2000), Argo float data and metadata from Global Data Assembly Centre, [DOI 10.17882/42182](https://doi.org/10.17882/42182). These data were collected and made freely available by the international Argo programme and the national programmes that contribute to it. Argo is a part of the Global Ocean Observing System. Source [KMA WMO 6990659](https://data-argo.ifremer.fr/dac/kma/6990659/6990659_prof.nc), downloaded for this analysis on the environment date 2026-12-19, native file history 2025-10-29T09:03:28Z, archived unchanged here. The URL can change content. The DOI identifies the collection. Use the original attribution and provider terms. No separate licence or independent calibration certificate is inferred. Platform type ARVOR, serial field n/a. This expands coverage on a previously used platform. Thirteen casts in the Phase 16 profile table refer to the same platform. Revisions and shared inputs preclude counting them as new independent replicates.
* Copernicus Marine Service, [GLOBAL_MULTIYEAR_PHY_001_030](https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description), GLORYS12 monthly reanalysis, product instance 202311. Reused under provider terms from `../../phase_16/glorys_shelf_2024.npz`, with source URLs and checksums in the adjacent `glorys_download.json` and level mapping in Phase 10a `scripts/acquire.py`. No new raw Copernicus files distributed. The original retrieval timestamp remains unresolved. Assimilation of a specific float is unresolved. Never count reanalysis and Argo as independent validation.

## Screening method and testable limits

The Argo file covers 26 June to 31 December 2024. Keep all 94 profiles in casts.csv including one position flag 3 and the 45 with no jointly accepted levels. Cycle 59 is absent. Require delayed mode, position and date flags 1, and adjusted pressure, temperature and practical salinity jointly flagged 1. Forty-nine profiles contain accepted levels. Integrate piecewise-linear in situ temperature (°C) and practical salinity along pressure in dbar. Take mean in 8–20 minus mean in 20–D, without extrapolation. T40 and S40 use D = 40 dbar. Changing D also changes sample coverage. These are diagnostic bins, with no assumption that either traces a fixed material parcel, a complete water column or the mixed layer. max_gap_dbar is the largest spacing anywhere in the accepted profile. Blanks denote unavailable values.

pairs.csv keeps all 93 adjacent file pairs per D. Distances use the great circle between reported positions on a sphere of radius 6371 km. For each supported pair minimize the larger absolute discrepancy in the two contrasts over one retention in [0,1], dividing by 1 °C and 0.10 practical salinity respectively. The supplement proves the resulting interval test. lo_1 and hi_1 are the extrema allowed by unit discrepancy. lo_2 and hi_2 double both allowances. Missing bounds with a reported minimum indicate an empty set. These illustrative thresholds absorb every source of mismatch and carry no probability guarantee.

| Lower limit D (dbar) | Usable casts | Pairs | Median minimum discrepancy | Exceed unit | Exceed double |
|---|---:|---:|---:|---:|---:|
|40|45|41|0.840|19|7|
|50|40|32|0.810|14|6|
|60|34|25|0.868|12|4|

For D = 40 the median separation is 8.52 km. Of six pairs within 5 km of reported locations, five exceed unit allowance. Three exceed double. In cycles 28–30 the coordinates are identical to reported precision, yet the two minima are 2.924 and 4.197. Repeated positions do not establish stationary sampling or equal parcels. The largest mismatch, 6.138 in cycles 14–15, spans 50.87 km. Filtering both profiles to a maximum vertical gap of 5 dbar leaves 9 unit and 3 double exceedances in 20 pairs. These are overlapping observations without independent trial probabilities. A violation falsifies the common-retention surrogate at those assumed discrepancy budgets on those interpolated data. Plausible alternatives include advection, freshwater forcing, gradient migration across the split, spatial offsets, sparse sampling and unequal tracer exchange.

## Independent transport requirements

For August 2024, advection.csv retains all 3,577 nominal grid cells within 122–126° E and 33–39° N, including land and unresolved cells as NaN. At the 0.494 m model level compute the dot product of monthly velocity and the centred spherical gradient of monthly potential temperature (adv_K_day in K/day). Multiply the SI tendency by density 1025 kg/m³, specific heat 3990 J/(kg K) and monthly model mixed-layer depth (m) to express the flux that would balance that term alone (equiv_W_m2). Positive values require heating. lower_C is the auxiliary 40.344 m temperature where available. Among 3,307 finite estimates the unweighted median, 90th and 99th percentiles of absolute equivalent flux are 9.58, 27.71 and 61.16 W/m². Net transport can be larger or smaller because the product of monthly means omits covariance, vertical shear and tidal phase. These percentiles cannot bound a real budget residual.

The [ERA5 single-level catalogue](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) was reached (HTTP 200), without matched flux extraction. For an independent check obtain all-sky net solar, net thermal, sensible and latent heat accumulations for identical intervals, respect the downward-positive convention, convert J/m² by the true accumulation length and account for penetrative radiation. Include wind stress and freshwater transport. ERA5 is atmospheric reanalysis and cannot itself certify flux error. The [HYCOM three-dimensional subset request](https://tds.hycom.org/thredds/ncss/GLBy0.08/expt_93.0?var=water_temp&var=water_u&var=water_v&west=123&east=125&south=37&north=39&time=2024-08-21T06%3A00%3A00Z&accept=netcdf4) timed out after 15 seconds. The inherited Phase 10a HYCOM shelf file for 15 August contains only surface temperature. No independent ADCP, microstructure, bottom flux or tidal dissipation data were matched. Models may use related hydrography, SST products and meteorological inputs. Trace each archive's ingestion logs before testing independence.

## Regional decisions remain open

| Setting | Field discriminator needed | Conditional design implication |
|---|---|---|
| Cold-pool core | External seasonal mask, bottom T/S and transport across its boundary | Weak transfer makes a deep-only response small. Advected cold water can mimic slow exchange. |
| Summer thermocline | Density-chain thickness and tracked interface motion | Early contrast can constrain decay if forcing uncertainty is smaller than the change. |
| Strong tidal mixing | Spring–neap ADCP shear and coincident dissipation | Fast decay erases rate sensitivity. Shared sensor offsets may still need calibration. |
| Tidal front | Cross-front velocity and gradient arrays resolved in tidal phase | Unresolved lateral replacement defeats one-column comparisons. |
| Shallow nearshore | Bathymetry, river inputs, bed flux and vertical coverage | A 40 dbar bin can be physically absent. Reject unsupported extrapolation. |
| Winter mixed water | Verify density homogeneity including salinity | Near-zero contrasts give no stable exchange inversion. |
| All unclassified sites | Independent standard and randomized sensor rotation | No assignment of a preferred action from these data. |

For a finite integrated exchange ceiling, constrain positive layer thicknesses and time window, then obtain a simultaneous envelope on total tracer discrepancy tighter than at least one final contrast while retaining a feasible positive retention. Co-locate calibrated tracer chains and flux stations with horizontal gradient arrays and ADCP. Resolve tides, moving-depth entrainment, unresolved eddy transport, radiation and bottom flux or bound their combined integral. A direct independent upper bound on exchange from validated turbulent flux and a contrast bounded away from zero offers another route. Inferring instantaneous exchange from integrated exchange additionally requires regularity or direct flux measurements. Until then the unconditional range is [0,∞), and no measured advantage of calibration, rotation or physical substitution has been established.

中文核对：新增同一浮标的多剖面记录，不能作为独立部署。尚缺逐平台同化记录、独立校准、不确定度覆盖和同步热盐收支。引用时保留 Argo 与 Copernicus Marine 来源，勿将项目代码许可套用于第三方数据。

Run `python ocean_physics/check.py` for a separate HiGHS linear-programming check using the exported casts. Across all 98 usable depth and pair combinations the maximum absolute difference from breakpoint enumeration was 1.78 × 10⁻¹⁵ in this run. This is a floating-point consistency check, without a claim of directed-rounding certification.
