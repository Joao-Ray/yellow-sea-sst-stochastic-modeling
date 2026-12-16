# When can surface observations identify the better ocean forecast?

*Directional uncertainty, marine-state dependence and the value of new observations in SST verification*

Research manuscript · Phase 6

## Abstract

Sea surface temperature forecasts are often ranked against analyses or satellite retrievals that share observations, differ in sensing depth, and sample the ocean unevenly. We ask which rankings can be identified under explicit constraints on the target temperature field. In a Yellow–Bohai Sea holdout that changed platforms and year, the two verification products were 3.066°C apart in root mean square, exceeding their two calibration limits combined by 0.665°C. Fourteen one-axis holdouts passed the geometric check, illustrating the importance of testing joint transport. Physical covariates slightly improved prediction of the paired product-switch margin in a held year, with gains confined to one of three joint year–region holdouts. In a persistent known-truth experiment, a conventional HAC interval declared a spurious winner in 17.64% of null paths. Fixed-bandwidth calibration under the known reference law reduced that rate to 4.03%, while reducing correct decisions for a 0.30°C² effect from 36.25% to 15.97%. Two preregistered-to-scoring geographic tiles yielded no decisive directional comparison. Observation placement targeted to the forecast contrast reduced simulated uncertainty under its design law, but coverage deteriorated under shared calibration shifts. These results identify practical checks for when a forecast ranking needs more observations or stronger calibration evidence.

## A ranking is a statement about a temperature field

Forecast verification ties a loss function to a target quantity and a sampling measure. A blended analysis, nighttime retrieval and point thermistor do not necessarily observe the same near-surface temperature. Valid microwave observations concentrate offshore. An analysis may retain coastal cells through its background field or by incorporating overlapping in situ and satellite sources. The problem matters whenever forecasts disagree where the observations do.

Let the finite target be the near-surface temperature vector T on a fixed calendar and grid, and let A and B be two forecast fields. We use the area-weighted square loss of B minus that of A, D(T), with positive D favouring A. Let g=B−A. Subtracting the two squared losses leaves the affine function D(T)=c−2⟨g,T⟩. Changing verification from product O to product S changes the contrast by 2⟨g,O−S⟩ on identical support. Both the direction and the footprint of the product error matter. An apparent change in ranking is possible even when the product-average SST is similar. Conversely, agreement between products can conceal a shared bias that changes the latent ordering.

A layered observation model writes each product as a depth, time and footprint operator on T, plus calibration, representativeness, shared and product-specific error terms. If unmeasured bias terms can absorb a common field shift, products alone cannot identify that shift. In a linear noiseless reduction with known operator and unknown nuisance terms, the ranking contrast is identifiable exactly when its extended direction lies in the row space of that operator. This is an application of standard linear algebra. An independent anchor can resolve a relevant null direction only if its measurement scale and transformation are understood.

## Calibration transport fails on a joint holdout

The original frozen 30-day Tree–EOF forecast contrast on 1,002 Yellow–Bohai nighttime dates was +0.01975°C² against AMSR2. Its HAC standard error was 0.16061°C². The archived RMSE advantage was 0.262%, compared with 0.237% from the reconstructed forecasts. Both are observed-product comparisons. The original archive audit recovered three objects with matching SHA-256 digests and is retained as part of the evidence. Reconstructed predictions are used in the new empirical diagnostics where specified.

We reproduced 17,483 strict iQuam matches, each within 20 km of a sea grid centre and three hours of the AMSR2 overpass. Calibration on nine platforms over 519 dates yielded limits of 0.704°C for OISST and 1.698°C for AMSR2. The joint held-platform and held-year sample on four platforms and 167 dates had a product separation of 3.066°C RMS. Any target inside both observation balls would require their radii to sum to at least this separation. The original limits sum to 2.401°C. No target satisfies both (Fig. 1a). The 1.277 multiplier needed for feasibility is a threshold and was never used to update the budget. Fourteen additional folds holding one dimension at a time were compatible by this check, which does not establish their coverage.

![Figure 1. Held-platform calibration and feasibility boundaries.](figures/Figure_1.png)

Argo profiles with valid near-surface measurements met no strict three-hour matchup in the earlier audit. The new Copernicus Marine platform inventory identifies candidate instruments, but it does not provide assimilation exclusions for the observations used here. A new NOAA mooring series has a recorded one-metre sensor depth and 451 valid daily values. It is outside the evaluation tiles and its ingestion into the analysis products is unverified. Each record limits what can be estimated about representativeness and calibration.

With a common residual radius r, the two product balls first intersect at r=R/2, where R is their weighted RMS separation. A second threshold is the first radius that admits a tie. Phase 6 extends the reporting to state-specific constraints. For disjoint physically defined strata with independently admissible fields and known masses, the pooled exact interval is the weighted sum of the sharp stratum-specific intervals. If a shared dynamical restriction couples strata, the same sum is an outer bound. Missing coordinates can carry a direction of the contrast even where the observed section is well constrained. The 288 Yellow–Bohai cells with no accepted night carry 43.72% of fixed area weight in the archived experiment.

## Physical state helps some comparisons and fails to transfer across the shelf

We estimated the change in 30-day Tree–EOF loss when switching from OISST to AMSR2, holding calendar date and grid cell fixed. Models estimated on 2023–2024 competed on 333 eligible 2025 nights. Calendar and position alone yielded a daily-difference RMSE of 1.147°C². Adding reanalysis mixed-layer depth, vertical temperature differences, temperature-gradient magnitude, wind stress, heat flux, water depth and current magnitude reduced it to 1.135°C². Adding actual observed area and forecast disagreement brought RMSE to 1.041°C². This last comparison uses diagnostic information about the observed footprint and has no issue-time prediction interpretation. In joint held-year and held-region folds, physical covariates alone improved prediction in the northern Yellow Sea and worsened it in the Bohai approximation and southern Yellow Sea (Fig. 2).

![Figure 2. Retrospective prediction of the product-switch contrast.](figures/Figure_2.png)

A low temporal average error could still hide season-dependent signs or calibrated odds. We evaluated the seasonal product-switch components under common support and report their estimands in the supplement. The matched Yellow–Bohai sample required a common RMS radius of 0.81568°C for compatibility and 0.82189°C for a tie. The dimensionless tie threshold was 0.5445 times the product RMS gap in winter and 0.5955 in summer. The summer sample comparison at a radius ratio of 0.55 favoured EOF–AR throughout the two-ball projection. Its sampling-aware outer interval still included zero. These are sensitivity calculations conditional on the assumed radii.

## Shared observational errors alter the value of agreement

In a known-truth field experiment, a source mean and a Triple Collocation-style covariance calculation attained 30.33% and 21.33% coverage under correlated source errors. A correlated Gaussian model widened the interval to 1.485°C² and attained 98.08% coverage, declaring the correct direction in only 7.25% of paths. Adding independent anchors of known error reduced width to 0.410°C², with 95.67% coverage and 73.08% correct decisions. The simulation specifies the anchor errors and covariance parameters. Applying calibrated radii to a second product with an added shift left all balls geometrically compatible in one design, with true simultaneous inclusion of just 0.5% (Fig. 3 and Supplement).

![Figure 3. Simulated recovery under known shared-error laws.](figures/Figure_3.png)

We examined 576 scenarios that varied the true population margin, proxy noise, footprint coverage, temporal persistence, spatial range, product error correlation and assigned state bias. For Gaussian margins, sign disagreement is the sum of the two marginal negative probabilities minus twice their joint negative probability. In the zero-mean equal-scale case it is arccos(ρ)/π. This probability decreases with correlation even if common bias or variance obscures the latent sign. To visualise a directional decision we additionally bound the unobserved contribution and propagate the sampling variance of the weighted proxy mean. With persistent noise or low support, the simultaneous effect of these terms leaves broad regions where the decision is withheld (Fig. 4). The dimensionless boundaries are conditional on their generating laws and temperature-scale conversion.

![Figure 4. Selected slices of the known-truth identifiability experiment.](figures/Figure_4.png)

## Heat-budget proxies leave an unattributed remainder

The mixed-layer temperature tendency depends on net ocean heat uptake, penetration through the mixed-layer base, horizontal transport, vertical exchange and mixing. We estimated a centred tendency from monthly GLORYS surface temperature, horizontal transport from monthly surface flow and temperature gradients, and an area-mean NCEP/NCAR flux divided by reanalysis layer thickness. Across 34 months the median absolute difference among these linked quantities was 0.141°C d⁻¹. A flux change of ±20 W m⁻² and mixed-layer thickness variation of ±20% give an explicit sensitivity band. The difference and monthly proxy-switch margin had a rank correlation of +0.481, which became −0.198 after removing monthly climatological means (Fig. 5). The latter sensitivity limits a mechanistic interpretation. The budget uses surface fields and lacks entrainment flux, tidal mixing, penetrating radiation and analysis increments. It cannot isolate a governing process or attribute a reversal to a cold-water mass.

![Figure 5. Surface tendency, horizontal transport, regional forcing and the unclosed budget.](figures/Figure_5.png)

## Additional geographic support and cold-event verification

We fixed two new 36-cell tiles in the Kuroshio Extension and Mediterranean before scoring. The benchmark used the same Ridge and ExtraTrees families, predictors, weights and evaluation calendar in both tiles. Direct transfer gave OISST margins of −1.498 and −1.461°C². Both 60-day intervals crossed zero and the two Holm-adjusted p values were 0.178. Local standardization brought the margins to −0.010 and +0.069°C². The latter changed sign with OSTIA, to −0.073°C². Local fits marginally favoured ExtraTrees on both products across both regions. Geographic holdouts increase the number of physical settings, but the historical years coincide and the products can share observations. North Sea and equatorial Pacific results from earlier phases remain exploratory baselines (Fig. 6).

![Figure 6. Direct, rescaled and local comparisons in two held geographic tiles.](figures/Figure_6.png)

The Phase 5 anomaly-adaptive method decreased cold-event coverage in 2025 from 81.31% to 67.39%. We obtained 228 early monthly archives, constructed a 1991–2020 climatology and reconstructed issue-lagged intervals using only calendar variables and state ageing. The new fixed interval covered 83.74% of the 3,991 labelled 2025 cold cell-days. An origin-covariate quantile method reduced coverage to 68.98%. A 14-day block-maximum method raised coverage to 92.18% and expanded mean width from 6.51 to 9.57°C. Its interval score rose from 10.65 to 11.23. The fixed interval covered 95.67% of 1,016 labelled cold cell-days in the first eight months of 2026. No candidate consistently improved both cold coverage and score across these windows (Fig. 7). Events use realised OISST for labels only. Validating archived age cannot establish when historical inputs were actually obtainable.

![Figure 7. Coverage and width during the follow-up cold-event evaluation.](figures/Figure_7.png)

## Decision error, power and the value of a new observation

We compared eight interval procedures on 730-day simulations with 30-day overlapping forecast errors. In a persistent, zero-effect scenario, HAC, stationary bootstrap and time–space blocks yielded false direction declarations of 17.64%, 20.28% and 13.61%. A fixed-bandwidth procedure calibrated under the known reference law gave 4.03%, with loss of useful decisions. At a true advantage of 0.30°C², 36.25% of HAC paths declared correctly, versus 15.97% after fixed-bandwidth calibration. A separate three-model confidence-set procedure retained the true best set in 80.69% of the persistent zero-reference paths. Its other contrasts and decision structure differ from the single-pair endpoint. No correction that only addresses the sample variance can guarantee a correct ranking under informative missingness and unknown common bias.

At the archived 60-day long-run standard deviation of 5.337°C² per square root of calendar-day scale, a 1,095-day design provides approximately 9.5% power against 0.10°C², and the minimum detectable effect for 80% power is approximately 0.452°C². This power statement assumes a stable long-run variance and a normal two-sided test. Operator misspecification and lack of independent references further constrain interpretation.

For a candidate scalar measurement h and a target direction q, Gaussian posterior variance of the score falls by (qᵀKh)²/(hᵀKh+σ²). The formula rewards alignment with forecast disagreement, even where local temperature variance is modest. We compared six strategies at the same cost of 30 simulated measurement units with choices of location, depth and temporal frequency. Directional variance placement reduced mean interval width from 1.191°C² for random layouts to 0.595°C². Under the assumed law its correct declaration rate was 58.58%, versus 23.42% for random layouts. Under altered persistence, representativeness and calibration, the directional design's coverage fell to 65.83%. A two-law greedy design gave 78.25% in the altered case but remained below nominal coverage (Fig. 8). Actual deployment requires independent validation of the prior and observation operator.

![Figure 8. Equal-cost synthetic observation designs and shifted-law coverage.](figures/Figure_8.png)

## Discussion

The held-platform result establishes that error limits valid in one collection cannot simply be reused to identify a forecast winner in a related sample. Conditional geometric intervals and direction-aware network design formalise what new data need to constrain. A complete observational case still requires independent calibration of temperature depth, footprint and observation time, with recorded assimilation exclusions. Our observed product differences cannot establish that causal ocean-state changes produce ranking reversals. New spatial contrasts are consistent with the importance of transfer rules and observation support, while sampling uncertainty remains substantial.

The affine loss identity, optimisation and Gaussian design formula follow established work. Buccheri, Renò and Vocalelli optimise proxy combinations for predicted ranking reliability, including an SST application. This study tests a different empirical claim about whether supplied observation limits, masks and forecast differences can support a ranking. The strongest contribution is empirical falsification and documentation of its costs. Claims of general mathematical priority and physically universal regime boundaries await external evidence.

## Methods and availability

The analysis uses versioned NOAA OISST v2.1, RSS AMSR2 v8.2, NOAA iQuam v2.10, NOAA PMEL TAO, Argo GDAC, ETOPO1, GLORYS12V1, OSTIA REP and NCEP/NCAR Reanalysis 1. Fixed region weights, model settings, chronological splits, loss computations and statistical units are detailed in the supplementary information. Copernicus inputs are attributed to the E.U. Copernicus Marine Service. Product archives retain their own licences. The project repository publishes generated tables, plotting inputs, frozen settings, source code and audit logs. It does not redistribute the provider archives or individual matchup records. The independent prospective protocol from Phase 3 awaits valid event-time receipts.

## Selected references

- Buccheri, G., Renò, R. and Vocalelli, G. Taking advantage of biased proxies for forecast evaluation. *Journal of Econometrics* (2025). [DOI](https://doi.org/10.1016/j.jeconom.2025.106068)
- Stoffelen, A. Toward the true near-surface wind speed. *Journal of Geophysical Research* (1998). [DOI](https://doi.org/10.1029/97JC03180)
- McColl, K. A. et al. Extended triple collocation. *Geophysical Research Letters* (2014). [DOI](https://doi.org/10.1002/2014GL061322)
- Kiefer, N. M. and Vogelsang, T. J. A new asymptotic theory for heteroskedasticity-autocorrelation robust tests. *Econometric Theory* (2005). [DOI](https://doi.org/10.1017/S0266466605050565)
- Hansen, P. R., Lunde, A. and Nason, J. M. The model confidence set. *Econometrica* (2011). [DOI](https://doi.org/10.3982/ECTA5771)
- Huang, B. et al. Improvements of the Daily Optimum Interpolation SST Version 2.1. *Journal of Climate* (2021). [DOI](https://doi.org/10.1175/JCLI-D-20-0166.1)
- Donlon, C. J. et al. The OSTIA system. *Remote Sensing of Environment* (2012). [DOI](https://doi.org/10.1016/j.rse.2010.10.017)
- Hobday, A. J. et al. A hierarchical approach to defining marine heatwaves. *Progress in Oceanography* (2016). [DOI](https://doi.org/10.1016/j.pocean.2015.12.014)
- Krause, A. and Guestrin, C. Near-optimal sensor placements in Gaussian processes. *ICML* (2005). [DOI](https://doi.org/10.1145/1102351.1102385)
