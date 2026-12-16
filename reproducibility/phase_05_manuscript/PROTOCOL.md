# Phase 5 analysis specification

Base Phase 4 release 6b52237397ad11e11087a8dc74cfabe4e554c7ba (tree 0b18f50463464949e67c5d9ce6d1bad3daed62bb). These follow-up experiments use historical periods and some previously examined areas. They are internal stress tests and geographic comparisons.

## Daily synthetic experiment

Seed 51731 by scenario and independent stream. 1,096 target days, six ocean cells at 40 km spacing, 1,600 replicates per scenario plus 1,600 reference paths at zero contrast. Squared-loss contrast Ridge-like baseline minus candidate; generated models are symmetric offsets about the same 30-day conditional AR forecast. For both models the same future-independent spatial seasonal component is known. Bias, shared and differential error, time dependence, non-Gaussian shocks, thinning and permanent zero support vary. All paths are generated. Compare naive, 29-lag HAC, 59-lag HAC, 91-day batch intervals, an oracle null simulator and an analytic covariance upper bound in complete cases only.

## Common geographic analysis

Use Phase 4 geometries, Ridge and ExtraTrees; add the exact fixed 651-cell Yellow–Bohai mask. Fit 2019–2021, evaluate all 1,096 days in 2023–2025. Compare local normalized, source normalized plus target history, and raw direct. Verification is OISST all cells, common with OSTIA in all basins and AMSR2 only in Yellow–Bohai as a separate support. Score area-area weighted within days, then equal days. Reuse the Phase 4 fitting rule, 20,000 deterministic rows, no retuning. Report aged sensitivity with all three lags shifted by 16 and refit. No archive lead-time guarantee. Treat all new p-values as exploratory.

## Event intervals and mechanism

Historical locked 30-day Tree, 2023 fit feature scales, 2024 calibrate, 2025 untouched evaluation within this comparison. Use only originating forecast relative to calendar climatology to estimate the probability of a cold-like state. Compare fixed per-cell, season per-cell, and partially pooled forecast-anomaly bin scaling. Assess OISST-based event masks, 95% coverage, width and interval score. Archive training and calibration remain retrospective. Show native OSTIA and GLORYS fields in August 2024 with unchanged masks. Diagnose monthly surface advection and storage proxy on the GLORYS grid. Highlight July–September cold bottom water and stratification under stated thresholds as a reanalysis diagnostic.

## Anchor investigation

Revisit disjoint-platform and year failures without adjusting radii on the failed holdout. Probe public archives. Treat repeat records, correlated analysis products and entries with unverified instrument depth and assimilation status as inadequate for absolute calibration. Any trim or support rule is a sensitivity analysis.
