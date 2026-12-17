# Sparse low-rank recovery and stopping

The declared 2023/2024/2025 split supplies training, calibration and retrospective evaluation. No station is chosen using masked contemporaneous SST. Each estimate uses 24 temperatures and one simultaneous calibration reading. The 2025 days have been inspected in earlier phases, so generalization beyond these archives remains unverified.

## Common-window check

The inherited last-half-2024 rank-20 residual radius was 0.08291 °C² using exact projection. Recalculating with the entire 2024 calibration year gives 0.07775. The 24-site greedy covariance-weighted estimate instead requires 0.41536. The latter uses the final score error and incorporates both missed modes and coefficient recovery error. It is approximately 5.34 times as large as the matching projection-only value. This ratio describes two calibrated absolute-error quantiles and has no additive variance interpretation.

## Additional early-stopping analysis

After the main analysis, we added a four-look check using 6, 12, 18 or 24 readings and one common calibration per date. scripts/stopping.py uses the existing site order. Each look updates coefficients from the disclosed subvector. Its scale is the posterior standard deviation of the contrast with a 0.01 °C² floor added in quadrature. The full 2024 calibration score is the maximum standardized absolute error over the four looks. Its empirical 95% order statistic multiplies every look's scale. The maximum includes truncation errors, which vary by day. Comparisons with the last look in this table use the identical scaled bands. They cannot be directly interpreted as changes relative to the main fixed-radius procedure. Only the stopping time responds to the measured values. The full counterfactual path is computed for evaluating simultaneous coverage.

| Domain | First-decision mean price | Final-only price | Correct first / final | Joint coverage |
|---|---:|---:|---:|---:|
| Yellow–Bohai, rank 20 | 18.014 | 25 | 160 / 160 | 360/365 |
| Yellow Sea shelf, rank 5 | 8.907 | 25 | 330 / 329 | 349/365 |
| North Sea, rank 5 | 9.597 | 25 | 316 / 313 | 345/365 |

No wrong calls were observed among these retrospective dates. Calibrated intervals need not be nested, so earlier and final decisions can differ. Coverage fell below 95% in the North Sea. Prior examination of the archive, serial correlation and a single simulated measurement tape rule out a prospective 5% risk claim. This diagnostic was added after the primary manuscript analysis and is excluded from its abstract.
