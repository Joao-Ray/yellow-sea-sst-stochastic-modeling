# When can changing ocean observations support a forecast ranking?

## Abstract

A forecast ranking inferred from sea surface temperature is sensitive to where observations are taken, which products are used and how their errors change. In the Yellow–Bohai Sea, two products separated by 3.066 °C RMS on a joint platform and year holdout exceeded their transported budget of 2.401 °C. Fourteen overlapping one-axis holdouts did not detect the incompatibility. We derive a sharp false-declaration frontier within symmetric threshold rules under certified mean-bias and aggregate-variance bounds. We also derive a sharp sensitivity to two-way platform–state coupling when conditional error moments are invariant. An equal-cost synthetic observing design protects 95% coverage under its specified shift but gives up correct declarations and fails under unmodeled informative missingness. Separately, pre-frozen OISST experiments on 4,510 wet cells across the Kuroshio Extension and central Mediterranean fail to establish a primary transfer advantage. Together these results separate consequences of observation constraints from consequences of sampling and from evidence about a forecast ranking.

## Calibration can fail when sampling axes change together

For fixed forecasts \(A,B\), the difference \(D(T)\) between their squared errors is affine in latent target temperature \(T\). Changing an evaluation product changes this contrast to the extent that the product difference aligns with forecast disagreement. OISST blends observations and AMSR2 samples an offshore-biased nighttime footprint, so the products need not constrain identical temperatures. On the Phase 6 common-support holdout, the two products had RMS separation 3.066033 °C. The calibration limits summed to 2.401466 °C. The triangle inequality requires their sum to be at least the observed separation for any single target to satisfy both bounds. Fourteen single-axis screens passed, but overlapped, and the summaries do not identify residuals by both platform and state. Thus the mismatch falsifies that transported budget on the holdout. It does not localize the cause.

Consider a calibration population and a target population with the same platform and state margins but different pairing frequencies. If four conditional squared-error moments are invariant, the mean squared discrepancy is affine in the joint frequency of the held platform and state. Its change is the interaction contrast of the conditional moments multiplied by a change in the joint frequency. The unobserved frequency lies between the Fréchet endpoints. When its interval has positive length, a nonzero interaction makes the expected error nonidentified from margins alone. With conditional moments \((1,1,1,9)\) and margins one half, changing the coupling admits mean squared discrepancies anywhere from 1 to 5. Those are analytic witness values on arbitrary units, not reconstructed residuals. Conditional change and absent strata can weaken the model further.

![Observed transport and the directional boundary](figures/Figure_A.png)

## A sharp conditional declaration rule

Let \(d\) denote the target contrast and \(X\) a score computed on declared support. Suppose a valid analysis certifies \(|E X-d|\le B\) and \(\mathrm{Var}(X)\le V\), with \(V\) bounding dependence of the aggregate. The decision declares a winner for \(X>t\) or \(X<-t\); inside the interval it abstains. If a declaration at a true tie counts as wrong, the sharp supremum under this class equals the worst two-sided tie risk. Its formula switches from a second-moment bound to a one-sided bound when the variance is too small for a two-tail extremal law with the prescribed mean. Both expressions are attained for closed tails by finite-support laws. The strict-tail risk is their limiting supremum. Correct-declaration power has no positive uniform guarantee when \(|d|-B\le t\), and above that threshold has the sharp lower bound obtained from a one-sided moment inequality. This result uses classical finite-moment methods and is specific to symmetric threshold rules. It does not estimate a real-ocean bias or variance.

The bounds clarify when additional observations can make a difference. Shared errors can absorb components of the temperature field in the null space of the observation operator. In the respective linear reduction, an estimated sign is insensitive to this issue only if the contrast annihilates those directions or if extra observations restrict them. Missing target cells with physically certified temperature limits contribute a calculable interval by changing each cell to its sign-dependent endpoint. If limits are absent, or if a product preferentially misses a stratum, a small conventional standard error says little about the unobserved contribution. Extrapolating a certified score requires maintaining the same support and the same moment class.

## A wider physical diagnostic constrains interpretation

Monthly GLORYS12 salinity and potential temperature on 35.5° N were used to calculate TEOS-10 potential density anomaly. At 123° E the near-surface to 29.44 m difference was 0.002 kg/m³ in February 2024 and 6.94 kg/m³ in August. Both sections use the same 22 model levels and 67 native longitude centers; each has 1,213 joint valid cells. The late-summer density structure is consistent with strong seasonal stratification. It does not identify the origin or evolution of a cold water mass.

Over 34 inherited monthly heat-budget records, the correlation of the unexplained tendency and product-switch shift was +0.481. Subtracting month climatologies estimated without the target year gives −0.197. Controlling ranks for mixed-layer depth anomaly gives −0.309. The magnitudes depend on the small set of years; removal of a single year weakens the adjusted estimate as far as −0.039. The signed change is evidence against a stable positive association. Available proxy terms cannot identify the roles of tidal mixing, entrainment, vertical transport or assimilation increments. The median 0.141 °C/day residual remains unattributed.

![Density section and seasonal confounding](figures/Figure_B.png)

## Error control trades off against useful decisions

For a fixed 0.30 °C² effect with standard deviation 0.16 °C² and a 0.10 °C² bias cap, tests at stringent moment-class risk cutoffs offer no positive lower bound on correct declarations. Gaussian, t4 and skew generators do make some correct declarations, but their sample frequencies answer a different question from guaranteed power and deteriorate as the threshold increases. The long-run scale of 5.337 °C² from the earlier archive yields only 9.5% power at 0.10 °C² over 1,095 days under a two-sided normal model. At fixed calendar length, reaching 80% power at that effect would require the long-run standard deviation to fall to approximately 1.18 °C², a roughly 95% reduction in variance. That calculation has no prospective guarantee.

![Directional operating curves and calendar-length power](figures/Figure_C.png)

A synthetic shelf with eight candidate sites and mixed-versus-stratified regimes permits exhaustive comparison of finite layouts under equal costs. One design protects the moment interval against two covariance laws and a prescribed shared offset; other designs aim at nominal field or prognostic reconstruction. At six units under the correlated shift, nominal directional observations give 81.95% empirical coverage, a width of 0.286 °C² and 82.40% correct declarations. Moment-robust observations give 100% empirical coverage across 6,000 paths, a width of 0.933 °C² and 47.23% correct declarations. The gain in nominal coverage does not establish efficiency across targets. When missingness is imposed from unobserved temperatures and the diagnostic pipeline fills absent values with zero, robust coverage is 78.23%, outside its certification conditions. It is therefore necessary to check missing-support assumptions before reusing the fitted gain.

![Equal-cost observing network tests](figures/Figure_D.png)

## Expanded retrospective regional tests remain inconclusive

We froze larger OISST wet-grid boxes before downloading their temperatures. The Kuroshio Extension and central Mediterranean contain 2,963 and 1,547 retained centres, respectively. Ridge and ExtraTrees used the same 2019–2021 Yellow–Bohai training support and fixed lag predictors. Four direct-transfer tests used separately evaluated 2024 and 2025 calendar windows. Their block intervals all contain zero and the four adjusted p values are 1.00. The exploratory Mediterranean local fit in 2025 yields +0.619 °C² (pointwise 95% block interval +0.160 to +1.128). That experiment is not transfer. Both regions are retrospective tests against OISST and share training history; they cannot provide an independent demonstration of latent performance.

![Wider-area product-based model comparisons](figures/Figure_E.png)

For the inherited cold-event archive, synchronous calendar-block resampling shows that the 2025 block-maximum interval increased cold coverage by 8.44 percentage points (pointwise 95% interval 2.59 to 18.92) versus fixed intervals, with mean width increasing from 6.51 to 9.57 °C. The daily area-weighted score difference is +2.09 (−0.66 to +4.44), where lower is better. The partial 2026 replay cannot establish a positive coverage increment and has a positive score penalty. We found no joint acceptance on previously viewed data. These results cannot establish the performance of an operational cold-event predictor.

## Discussion

Two distinct failures matter empirically. A transported budget may not define any valid shared field on newly sampled dates and stations, while a compatible budget may still admit opposite signs. The joint-coupling calculation shows exactly how a platform–state interaction can cause the first failure under invariant conditional moments, but the available summaries cannot confirm that mechanism. The conditional decision frontier for the second failure quantifies what known bias and dependence would cost in terms of refusal. Neither result supplies those bounds for the realized shelf.

The Blue Ocean 101 archive advertises 46 April 2023 stations. Publisher metadata were obtained, but the workbook endpoint returned HTTP 403 and station-level calibration and ingestion history remain unavailable. Even a recovered single cruise cannot pass the prespecified platform and time thresholds. In the separate prospective preparation, geographic coordinates and historic training bytes matched the inherited freeze, and the pinned model produced two 651-cell arrays. Third-party RFC 3161 signatures were checked on both a historical input and the staging manifest, and a tampered manifest failed verification. These timestamps establish staging artifact existence and do not establish issue-time availability. We retain a restricted central proposition about what can be identified conditional on certified observations.

## Data availability and references

The source data, derived results, methods and conditional proof sources are in the linked repository release. Regional NOAA PSL subsets are included with URL and byte fingerprints. GLORYS salinity provenance includes versioned chunks and hashes; density was calculated with TEOS-10. Third-party source terms apply to each input.

1. Bertsimas, D. and Popescu, I. Optimal inequalities in probability theory: A convex optimization approach. *SIAM Journal on Optimization* (2005). [DOI](https://doi.org/10.1137/S1052623401399903)
2. Tibshirani, R. J. et al. Conformal prediction under covariate shift (2019). [Preprint](https://doi.org/10.48550/arXiv.1904.06019)
3. Cauchois, M. et al. Robust validation: Confident predictions even when distributions shift. [Preprint](https://doi.org/10.48550/arXiv.2008.04267)
4. Gibbs, I. and Candès, E. Adaptive conformal inference under distribution shift (2021). [Preprint](https://doi.org/10.48550/arXiv.2106.00170)
5. Buccheri, G., Renò, R. and Vocalelli, G. Taking advantage of biased proxies for forecast evaluation. *Journal of Econometrics* (2025). [DOI](https://doi.org/10.1016/j.jeconom.2025.106068)
6. Wang, Z. and Li, X. Seawater chemical parameters in April 2023 in the Bohai and Yellow Seas. *Mendeley Data* (2024). [DOI](https://doi.org/10.17632/nnr7xnfybc.1)
