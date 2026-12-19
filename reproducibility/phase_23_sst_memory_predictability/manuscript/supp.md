# Supplementary material • JOUC research draft

## S1. Data support

The mask uses the 1982 initial valid SST field intersected with the interior of polygon 4303. All annual first-day masks agree. ETOPO1 median depth is evaluated within 0.125 degrees of each grid center in both coordinates, excluding nonpositive estimates for depth associations. The atmospheric nearest-neighbor grid is much coarser than OISST. GLORYS mixed-layer thickness is interpolated from a single August 2024 field. These are exploratory covariates.

## S2. Stochastic reference

For a mean-reverting Gaussian anomaly with constant rate λ and diffusion σ, integration over h days gives mean exp(−λh) times the current anomaly and conditional variance σ²[1−exp(−2λh)]/(2λ). The exponential factor multiplies the initial value after applying an integrating factor. Integrating the squared noise kernel gives the variance. Moment estimates use λ = −log r₁ and σ = SD times the square root of 2λ. This conversion requires positive r₁ below one and a stationary reference. The empirical estimates are descriptive when innovations remain correlated. The integral diagnostic sums correlations through the last positive lag before the first negative value, adding half the zero-lag value. The spectrum uses Welch segments of 1,024 days.

## S3. Validation

All forecasts use a new background and new spatial modes each year. AP adds the origin anomaly to the fitted target background. The geometric model raises training lag-one correlation to the lead. Linear lag models fit each lead without an intercept after preprocessing. The randomized model uses a minimum leaf of twelve and at most thirteen levels of splitting. Gain intervals resample ten verification years with equal year weight, whereas pooled point estimates use equal dates. These are descriptive intervals. For 2019–2025 we also estimate a symmetric interval radius from the previous verification years’ 95th percentile absolute error and report a Gaussian continuous ranked probability score using the historical error standard deviation. Coverage can change with season. Annual spatial correlations do not yield independent replications across neighboring cells.

## S4. External sample

iQuam v2.10 observations require platform types 2, 3, 4, 6 or 8, a nonempty identifier, quality 5, SST flag bit zero clear and −2 to 35 °C. Bit one separates day from night. Matched UTC days use chord distance below 15 km. A single valid cell suffices for iQuam. RSS satellite screening requires −3 to 35 °C and UTC hour in [0,24). There were 31 ascending and 32 descending valid satellite days. Repeated measurements, partial footprints and shared inputs limit the comparison. See results/external_daily.csv for all daily errors.

## S5. Reproduction

See scripts/data.py, memory.py, forecast.py, robust.py, sensitivity.py and external.py, their input manifests and the build script. Plotting sources are in results. The exploratory thresholds were selected for interpretation, not as operational guarantees.
