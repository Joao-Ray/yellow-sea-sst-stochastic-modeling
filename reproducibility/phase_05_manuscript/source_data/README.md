# Numeric data for the Phase 5 figures

These nine NPZ files hold the values plotted in the [published figures](../figures/). They match the figure data in the Phase 5 manuscript package byte for byte. [Figure captions](../CAPTIONS.json) and the [plotting script](../scripts/figures.py) define the panel variables, units, transformations and masks. The [data manifest](../DATA_MANIFEST.csv) records the upstream products and data access.

## File and array layout

| File | Contents |
| --- | --- |
| [Figure 1](Figure_1.npz) | OSTIA SST, ETOPO1 depth and GLORYS12V1 surface currents, mixed-layer depth, temperature gradient and density contrast |
| [Figure 2](Figure_2.npz) | One OISST verification field, archived forecasts and their contrasts on the original grid |
| [Figure 3](Figure_3.npz) | Mean OISST, AMSR2 and OSTIA on the shared nighttime footprint, with product and loss contrasts |
| [Figure 4](Figure_4.npz) | Feasibility and tie radii, radius differences, and conditional identification bounds |
| [Figure 5](Figure_5.npz) | Observation coverage and aggregated station matching summaries |
| [Figure 6](Figure_6.npz) | Simulated coverage, false and correct directional decisions, and abstention |
| [Figure 7](Figure_7.npz) | Monthly OISST anomalies and archived forecast-loss contrasts |
| [Figure 8](Figure_8.npz) | Forecast-loss contrast fields for three regions and three transfer settings |
| [Figure 9](Figure_9.npz) | Event fractions, mean interval width and conditional cold-event coverage |

For maps, fields named `0_x`, `0_y` and `0_value` give the longitude grid, latitude grid and field for panel a. Panel indices are zero-based. Raster arrays use latitude by longitude order, and NaN values represent masked or unavailable cells. Figure 1 includes sampled current components and their vector coordinates. Figure 7 also gives the contrast field used to draw each month's zero contour. All rasters retain the coordinates of the underlying analysis or diagnostic.

For Figure 5, `matching` contains `O`, `A`, `R`, `upperO` and `upperA` in that order, for the calibration, holdout and combined rows at 20 km and 3 h. The accompanying [Phase 4 table](../../phase_04_validation/logs/matching.csv) supplies labeled rows. Figure 6 stores four arrays with rows in [scenario order](../results/daily_design.json) and columns Naive, HAC29, HAC59, Batch91, Null ref, Null blend and Variance + bias. The arrays store fractions. Labels in the plots display percentages.

From this directory, run `shasum -a 256 -c SHA256SUMS` to verify the release arrays. Load an example with `numpy.load("Figure_1.npz", allow_pickle=False)`. These files support inspection of the plotted values. Recomputing the experiments and plots also requires the inputs documented in the [supplement](../Supplement.pdf). Individual platform records, raw product downloads and serialized model objects are outside these archives.

## Data credits and terms

- NOAA/NCEI [OISST v2.1](https://doi.org/10.25921/RE9P-PT57) and [ETOPO1](https://doi.org/10.7289/V5C8276M). Station summaries use [NOAA iQuam](https://www.star.nesdis.noaa.gov/socd/sst/iquam/).
- [RSS GCOM-W1 AMSR2 Daily Environmental Suite v8.2](https://doi.org/10.56236/RSS-bq). AMSR2 data are produced by Remote Sensing Systems and sponsored by NASA. See the [RSS guidance for web and research use](https://remss.com/support/faq/).
- Generated using E.U. Copernicus Marine Service Information. [OSTIA REP](https://doi.org/10.48670/moi-00168) and [GLORYS12V1](https://doi.org/10.48670/moi-00021). See the [Copernicus Marine licence and attribution guidance](https://help.marine.copernicus.eu/en/articles/4444611-citing-copernicus-marine-products-and-services).

Provider terms apply to the source data represented in these arrays. The repository software licence does not supersede them.
