# Figure source data

Run `sha256sum -c SHA256SUMS` inside this directory. The exact provenance bases are the Phase 5 release at `ba630a2`, Phase 6 scientific release at `f0816e4`, and the latest editorial branch at `c946598`. Tables and NPZ files copied without numerical changes keep source precision. `prepare_data.py` reproduces the copies and monthly area fractions. `acquire_section.py` and `acquire_argo_context.py` preserve URLs and input hashes.

| Figure | Numerical and geographic files | Quantity and source |
| --- | --- | --- |
| 1 | `shelf_context.npz`, `archived_forecasts.npz`, `land_shelf_10m.geojson`, `glorys_section.csv` | Phase 5 OSTIA, ETOPO1 and GLORYS12 archived fields. Grid coordinate extent and newly extracted transect |
| 2 | `matched_sst.npz`, `archived_forecasts.npz`, `land_shelf_10m.geojson` | Phase 5 matched 0.25° fields and signed frozen forecast errors |
| 3 | `empirical_diagram.csv` | Inherited sharp and sampling-aware contrasts. The exact curve is evaluated with the repository two-ball lens at every plotted radius |
| 4 | `night_support.npz`, `anchor_gates.csv`, `anchor_holdouts.csv`, `land_shelf_10m.geojson`, `argo_context.csv` | Accepted nighttime fraction, iQuam matched calibration and test summaries, and separately verified Argo locations |
| 5 | `calibrated_risk.csv`, `inference.csv` | R3 named generator results and Phase 6 dependence simulations. Additional Wilson intervals use tabulated replicate counts |
| 6 | `paired_product.csv`, `cross_region.csv`, `historical_transfer.csv`, `land_world_110m.geojson` | Paired R2 replay, prelocked primary tests and exploratory predecessor tiles. New tile centres in plotting code are midpoints of Phase 6 frozen bounds |
| Extended Data 1 | `monthly_spatial.npz`, `monthly_sign_fraction.csv`, `state_prediction.csv`, `land_shelf_10m.geojson` | Phase 5 monthly archive, cosine-latitude summary and Phase 6 state holdout estimates |
| Extended Data 2 | `glorys_section.csv`, `glorys_section_provenance.json`, `heat_budget.csv` | Native monthly potential-temperature section and inherited GLORYS–NCEP diagnostic |
| Extended Data 3 | `latent_models.csv`, `synthetic_budget.csv` | Known truth coverage, geometric compatibility and simultaneous actual inclusion |
| Extended Data 4 | `phase_diagram.csv`, `power.csv` | Discrete Gaussian design conditions and long-run-variance power comparison. Norm curves use the archived 5.337 parameter |
| Extended Data 5 | `network.csv`, `network_layout.csv` | Fixed-cost synthetic designs and site placement |
| Extended Data 6 | `extreme_intervals.csv`, `extreme_daily.csv` | Block-bootstrap intervals, empirical coverage, width, score and daily counts |

The NPZ panel arrays retain longitude `i_x`, latitude `i_y` and `i_value` grids in latitude–longitude order. NaN encodes missing values. The context current components have separate native subsample position arrays. Section CSV temperatures are potential temperature in °C. Blank cells come from provider fill values. Its positive depths are the negation of the signed source elevation coordinate, verified against the raw coordinate values. Neither the science table nor the plotting code fills missing cells.

Sources and applicable licences include [Argo GDAC](https://doi.org/10.17882/42182), [ETOPO1](https://doi.org/10.7289/V5C8276M), [OISST v2.1](https://doi.org/10.25921/RE9P-PT57), [RSS AMSR2](https://doi.org/10.56236/RSS-bq), [iQuam](https://www.star.nesdis.noaa.gov/socd/sst/iquam/), [OSTIA REP](https://doi.org/10.48670/moi-00168), [GLORYS12V1](https://doi.org/10.48670/moi-00021), [NCEP/NCAR Reanalysis 1](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html) and [Natural Earth public domain](https://www.naturalearthdata.com/about/terms-of-use/). OSTIA and GLORYS panels were generated using E.U. Copernicus Marine Service information. Argo observations were collected and made freely available by the International Argo Program and the national programmes that contribute to it. Source licences apply to their derived values.

The plotting release does not duplicate the original iQuam individual matchups, serialized archive models, raw provider tiles or proprietary font files. Re-fitting the previous models requires their original caches described in the inherited reproducibility reports. Offline figure rendering only requires the data in this directory and the published plotting dependencies.
