# Frozen regional transfer

The Phase 6 domains each had 36 cells. Phase 7 defines two broad dynamical domains on the native NOAA OISST v2.1 0.25° grid. The Kuroshio Extension box contains 2,963 retained ocean cells; the central Mediterranean box including adjacent shelf waters contains 1,547. The boxes do not represent entire oceans. The valid wet mask is checked over 2019–2021, prior to evaluation years, and no cells are subsequently dropped from a test. The wider source Yellow–Bohai box is used for fitting. Records are retrospective OISST analyses. The products are not independent ground truth.

Train in 2019–2021 with Ridge and ExtraTrees using the inherited lag and season feature structure. Evaluate 2024 and 2025 in separate windows. Geographic transfer is the primary test; the local model and a training-period standardization in each domain are reported as comparators, with no priority over the frozen direct test. The contrast is area-weighted Ridge minus ExtraTrees MSE, positive favoring ExtraTrees. Bootstrap intervals are pointwise 95% circular 60-day block intervals. All four primary direct tests share a Holm-adjusted p of 1.00, and no interval lies beyond a practical-effect boundary of ±0.10 °C².

| Region | 2024 direct contrast and pointwise 95% | 2025 direct contrast and pointwise 95% |
| --- | --- | --- |
| Kuroshio Extension | −1.668 [−5.118, +1.061] | −0.934 [−3.503, +1.478] |
| Central Mediterranean | +0.201 [−1.698, +2.465] | +0.624 [−1.436, +3.046] |

The Mediterranean 2025 locally fitted comparison is +0.619 [ +0.160, +1.128] °C² in this archive. That pointwise result is exploratory, within-region, and not a transfer or independent-product finding. Reporting it as a successful primary test would change the estimand. The regional phase does not currently contain a broad-area OSTIA product comparison.

[17 exact NOAA retrievals](source_data/REGIONAL_INPUTS.json) · [Native netCDF inputs](source_data/noaa_oisst_ncss/) · [Cell support](source_data/regional_cell_support.csv) · [All regional estimates](results/regional_scores.csv)
