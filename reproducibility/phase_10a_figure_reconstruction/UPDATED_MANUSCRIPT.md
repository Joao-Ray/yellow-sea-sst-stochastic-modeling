# Limits and Opportunities of Adaptive Ocean Observations for Reliable Forecast Ranking

## Abstract

A forecast comparison can be sensitive to measurement errors along a small number of spatial directions. We asked when paying for calibration and choosing observations sequentially can resolve a practically meaningful difference in squared error. We coupled finite-catalogue sequential tests with a retrospective sparse reconstruction of sea surface temperature and a two-region virtual observing experiment. On 5,000 synthetic trajectories with a common 1.5 °C shift, synchronous calibration and adaptive selection reduced false declarations from 24.96% to 0.10%. The calibrated rule spent 9.53 units on average against 11.57 for a calibrated fixed ordering. A persistent error left after calibration defeated a separate sign-based procedure. For archived Yellow–Bohai forecasts, a 20-mode reconstruction from 24 simulated readings and one calibration produced a score interval covering 98.36% of 365 daily reference contrasts and correctly identified a practical winner on 41.37% of days. Every trajectory-day in the limited HYCOM observing network remained undecided. These findings locate the value of calibration in the observation model and expose a gap between simulated efficiency and the evidence needed for ocean deployment.

## Introduction

An ocean forecasting group has a choice between buying another reading and checking whether its sensors share a common error. The two expenditures can have different effects on the decision to prefer one forecast over another. A sensor at a front may help estimate a large temperature difference. A calibration measurement may help determine whether that difference is real. Both decisions depend on the spatial pattern of forecast disagreement (Figs. 1 and 2).

Forecast evaluation against a noisy proxy has a substantial literature. Patton (2011) describes loss functions and conditions that preserve orderings under imperfect measurement. Buccheri, Renò and Vocalelli (2025) examine the use of biased proxies for forecast evaluation. In our historical Yellow–Bohai analysis the measured separation of two products exceeded the sum of the transported station error bounds. Product agreement and disagreement alone therefore offered little guidance about the latent ordering. We study a complementary decision problem in which acquiring evidence carries a price and a model can be left unranked.

We evaluate three questions. How much of the apparent obstacle comes from the set of admissible ocean states? Can a direct estimate of the loss contrast recover the ranking from sparse observations? Does an adaptive calibration policy still help when the error model changes? Each experiment specifies the reference that defines a correct decision.

## Mathematical framework

For two frozen forecast vectors a and f on the same support, let D be the weighted mean squared error of a minus that of f. The weights are nonnegative and sum to one. Expanding both errors gives D = c + qᵀT, where c is the weighted difference of squared forecasts and q is minus twice the weighted forecast difference. This cancellation makes the evaluation a scalar recovery problem. A positive contrast greater than 0.10 °C² favours f. A contrast below −0.10 °C² favours a. A declaration in the intervening band counts as an error. A valid interval must clear the corresponding threshold strictly.

We distinguish three sources of uncertainty. A physical uncertainty set limits possible temperature fields. A stochastic observation model links a measurement to the target field. The target itself can differ between an archived analysis and an in situ temperature measured at a specified depth. Our experiments address the first two sources conditional on a chosen reference. The last requires observational evidence about source independence.

## Identifiability and observation cost

For a low-dimensional representation T = μ + Uz + r, write M = [HU, B] for the joint observation matrix of the retained coefficients and nuisance offsets. The admissible linear recovery weights l solve Mᵀl = (Uᵀq, 0). A null direction of M that changes the target precludes unrestricted noiseless recovery. The supplement gives a sharp residual and noise radius, a price criterion for linear recovery, and the scalar case in which its upper and lower bounds coincide.

The earlier exact-disclosure analysis provides a benchmark (Fig. 5f). Given a realized field, a hindsight observer can choose the coordinates that move the favourable endpoint most. On 325 of 365 days the complete Yellow–Bohai OISST field in 2025 supported a practical winner. Even the least demanding of these days required 327 exact readings under the broad temperature box. Median cost was 564 unit-price readings. Under a scenario that charged twice as much for every fifth cell, the median minimum price was 671. The remaining 40 days were inside the practical band. These bounds refer to an unrestricted box and hindsight selection.

Figure 5a–e adds an exact, fixed-sample sensitivity analysis in a scalar Gaussian analogue. If n observations have noise standard deviation σ and correlation ρ, their mean has variance σ²[ρ + (1−ρ)/n]. We consider an unknown common additive offset of magnitude at most B and a practical tie band of ±0.1 °C. For a symmetric threshold h the worst false-declaration probability over the tie band occurs at the largest admissible mean magnitude, 0.1 + B. The threshold solves the sum of the two Gaussian tail probabilities at that mean at level 0.05. For a positive true effect d outside the tie band, the lowest correct-declaration probability occurs at mean d − B. A paired reading removes B and adds independent reference variance 0.08²/n at an extra unit per read. For each evaluated parameter combination we find the smallest integer n meeting 80% worst-case correct declarations. Correlation leaves a variance floor even when observations are numerous. The scalar temperature effect in this exercise differs from D, whose unit is °C², and the rule is specific to a fixed sample size.

## Robust sequential observation

In a finite catalogue each entry specifies an ocean field and its practical class. A raw reading contains the local signal, a shared offset and sensor noise. A synchronous calibration action measures the same offset with independent noise. Differencing eliminates a common time-varying offset when the response coefficients agree. We charge an extra unit for every paired attempt.

One implementation eliminates candidates by the ratio of a uniform likelihood mixture to each candidate likelihood. A second places bounded bets on the sign of each candidate residual after calibration. Both use the same threshold of 20 and permanently remove crossed candidates. The sign procedure tolerates errors with balanced conditional signs. It can fail when observing a positive error is less likely than observing a negative one. We abstain on an empty catalogue, an unresolved budget limit or a retained set that cannot establish a practical winner. A surviving incorrect state can remain internally consistent.

The adaptive rule selects the affordable observation with greatest squared separation per unit price between its best surviving entry and its best surviving rival from another practical class. The fixed calibrated comparator ranks sites by absolute score sensitivity per price. This is a heuristic comparison. Global optimality for the noisy catalogue remains open.

## Ocean reference experiments

We used three distinct designs. A finite-state simulator supplies known decision labels and repeated error paths. A retrospective OISST exercise reconstructs the loss direction from sparse simulated measurements (Fig. 3). Daily HYCOM fields provide spatially evolving temperature and currents for moving instruments (Fig. 4). The last two designs evaluate agreement with archived products. Neither determines which forecast best predicts an independently measured seawater temperature.

Two small shelf windows cover 122–124° E, 35–37° N and 1–3° E, 55–57° N. Both have appeared in earlier work. We used the same 30-day persistence and unscaled seven-day trend adjustment in each window. For the larger 651-cell domain we retained the historical EOF–AR and ExtraTrees forecasts. The two forecast comparisons have different distributions of effect size, so their declaration rates serve different questions.

## Results

### Shelf environment and product support

Native HYCOM and GLORYS12 fields place the forecast grid in the wider Yellow–Bohai system (Fig. 1). Differences between the frozen forecasts are spatially heterogeneous. On 15 August 2024 OISST, OSTIA and HYCOM differed even at shared centres (Fig. 2j–l). The products have different grids and temporal supports. This diagnostic does not establish which product was closer to a seawater measurement. The magnitude and sign of q determine where those discrepancies could affect the score contrast.

### Calibration changed the cost of a reliable decision

We rechecked the archived 5,000-path experiment. It reported correct decisions on 80.8% of paths for either ordering, with mean costs 12.2868 fixed and 8.5064 adaptive. The original adaptive error rose from 0.02% to 26.26% when the shared offset increased by 1.5 °C. We then used a fresh random stream and charged for calibration in a matched comparison (Fig. 6e).

At the same additional shift, 1,248 of 5,000 paths produced a false declaration under the original rule. The paired adaptive Gaussian method made five false declarations, with a two-sided exact 95% binomial interval of approximately 0.032–0.233%. It correctly declared on 81.28% of paths at mean cost 9.526. Fixed paired acquisition correctly declared on 75.60% at cost 11.57 and made four errors. Both procedures used the same nominal 5% risk limit. The results give no evidence of a lower error rate for the adaptive ordering. When the original model was correctly specified, it achieved the same correct-decision fraction as the paired adaptive method at lower cost, 8.3562.

Paired sign tests made zero errors in this catalogue run. The upper two-sided 95% confidence limit was 0.074%. They required 23.41 units on average and correctly declared on 75.84% of paths. The trade-off depended on the error family and the price of a reference.

Rebuilding the catalogue using released 2023 OISST and the archived forecast panel allows the declaration and stopping curves to be evaluated across budgets (Fig. 6a–d). These are prefixes of paths from the 32-unit policy. Under the injected shift the replay reached 19.42% false declarations for raw acquisition and 0.04% for paired adaptive acquisition. At cap 32 the replay's paired adaptive correct fraction is 81.36%. The original frozen forecast cache is absent from the release, and the raw shifted and paired sign endpoints are sensitive to this reconstruction of the inputs. Figure 6e and the preceding paragraphs retain the original benchmark estimates. In the matched paired comparison the observation cost and calibration model stay fixed, so changing the ranking rule isolates acquisition order within the simulator.

### Shared residuals defeated conditional risk control

A separate 40-action simulation varied the error law while leaving the decision band fixed (Fig. 6f). With a common shift of 1.5 °C, the paired sign rule made erroneous declarations on 0.52% of paths. A residual shared across all reads after calibration increased this to 15.12%. Selective loss of readings based on the current error sign reduced true-state retention to 83.58%. In an adversarial alias experiment a state generated measurements indistinguishable from its reversed practical class. The error rate reached 78.30%. The alias is a constructed limit case. It measures a possible failure mechanism without estimating its prevalence.

In this single-direction family all pairs of distinct hypotheses induce the same order of separation per price. Fixed and adaptive sign rules consequently had identical performance. Changes of the measurement law and changes of the acquisition order should be evaluated separately.

### Sparse readings recovered only part of the ranking information

The inherited rank-20 EOF calculation used the full verification field to compute its projection. We reproduced its 0.08291 °C² contrast radius and 308 of 365 simultaneous field coverages from the archived results. With the full 2024 calibration year used here, the exact-projection contrast radius was 0.07775 °C². Estimating coefficients from 24 readings with a noisy shared reference increased the corresponding empirical radius to 0.41536 °C² for the covariance-weighted greedy design. It covered 359 of 365 daily contrasts, declared correctly on 151 days, declared incorrectly on zero and abstained on 214.

The same rank with shrinkage at fixed random sites yielded 154 correct declarations and 353 covered contrasts. Greedy site choice improved contrast error while the fixed design declared correctly on three additional days. For greedy sites the mean condition number rose from 13.7 at rank 5 to 68.7 at rank 20. A forecast-directed design can be poorly conditioned for reconstructing the entire field.

The single-day rank-20 example in Fig. 3 separates score error after station-limited estimation from the omitted projection component visible only in a withheld reference. Its narrow model-conditional coefficient uncertainty cannot be interpreted as the empirically calibrated score radius. The retained basis explains nearly all 2023 training variance while spatial errors in the target direction persist.

### Regional coverage and mobile sensing

Under a common rank-five design with noisy calibration, contrast coverage was 96.16% on the Yellow Sea shelf and 93.15% in the North Sea. The North Sea missed the empirical 95% target (Fig. 8c). The corresponding correct fractions were 81.92% and 72.88%. The effect sizes and the training distributions differed between windows. Two previously examined areas cannot identify a universal geographic effect.

In each area the HYCOM network followed 31 consecutive August days and seven February days in 2024, with 32 simulation paths for each period and movement rule. In August, forecast-directed movement reduced mean score width from 69.78 to 68.50 °C² on the Yellow Sea shelf and from 50.30 to 50.12 °C² in the North Sea. All decisions remained unresolved in both months. Each network acquired fewer than four timely observation constraints per day on average. This sparse network under a broad temperature box supports no claim of operational ranking skill.

The spatial replay shows why the network continues to abstain (Fig. 4). A few observations tighten marginal bounds, while many cells remain close to the original 38 °C range. A handful of timely constraints cannot rule out both practical classes over the broad admissible box. This result applies to the virtual network and reference setup.

Seasonal GLORYS12 departures and two profiles document the contrast between the more vertically uniform winter temperature and the stratified August shelf (Fig. 7). These retrospective reanalysis fields provide physical context. They do not test whether the vertical structure caused a change in observation value.

## Discussion

The cost of a reliable ranking depends on the relation between the measurements and the forecast contrast. When a nuisance offset lies along an influential target direction, measuring it can be worth more than an additional temperature observation. When errors survive differencing, even an apparently decisive catalogue can be wrong. No algorithm can distinguish opposite labels if the two labels induce the same observation law.

The archive experiments expose two reasons to resist extrapolation. First, a small residual after full-field projection can understate the uncertainty of an attainable estimate by several fold. Second, a good average performance across ocean states need not achieve coverage in an individual region. The first issue calls for calibration of the complete acquisition and estimation procedure. The second calls for validation in new deployments.

The dynamic experiment also clarifies why the low-rank and network results differ. The low-rank study has 24 readings and constrains the field through a training archive. The moving network has a much smaller number of timely instruments and makes only broad physical assumptions. Their difference cannot be attributed to an adaptive rule. The practical test for the next study is whether contemporaneous calibration can be documented independently and whether the remaining errors preserve conditional sign balance.

## Methods

### Simulation construction

The matched test uses 16 temperature patterns derived from 2023 fields and the archived forecast contrast for 15 August 2024. We translate each pattern along q to a known value selected cyclically from −0.35, −0.20, 0, 0.20 and 0.35 °C². Three shared offsets give 48 catalogue entries. Temperature noise has standard deviation 0.25 °C, calibration noise 0.08 °C. A reading costs one or two units depending on site index, plus one for a paired reference. Each site can be used once. Each policy sees the same potential errors by site within a path and a maximum price of 32.

In a separate simulator the signal is a cosine baseline plus a scalar contrast times one plus 0.7 times a sine over 40 equally spaced points. The five contrasts are −0.40, −0.16, 0, 0.16 and 0.40 °C². We test 12 scenarios at price 64 including time-varying bias, Student noise with two degrees of freedom, doubled scale, informative loss, coherent noise, instrument faults and aliasing. The 5,000 paths per scenario are independently generated within the synthetic model. The sign method averages persistent bets of opposite directions and absolute stake 0.8. The 48-entry implementation directs the bet toward the current most plausible state. We use exact binomial error intervals for each simulation cell. These intervals do not correct for searching across scenarios.

### Sparse reconstruction and calibration

We center the 2023 OISST matrix and retain 5, 10 or 20 right singular vectors. A fixed, seeded 24-site sample or a greedy conditional variance reduction rule uses the forecast contrast and training covariance. The greedy update conditions on a candidate site with independent temperature variance 0.16². A separate simultaneous reference estimates the offset with standard deviation 0.08 °C. The paired estimator uses the resulting common covariance term. An observation-side offset varies sinusoidally. Coefficients are estimated from selected rows before the withheld reference score enters the assessment.

Comparators include least squares, generalized least squares, fixed-penalty ridge, low-rank Gaussian posterior means, five-step Huber reweighting and an exponential kernel predictor with 60 km range. We calibrate on absolute errors of the complete estimated score in 2024 and evaluate 2025 without retuning. The half-width is the ceiling of 0.95 times the calibration count plus one in rank, with the multiplication applied to the count plus one. For field bands we use the analogous maximum absolute cell error. Serial dependence and previous inspection of the archives make these empirical checks. The design conditions on the simulated measurement noise realization and the chosen site layout.

### Ocean sampling and evaluation

The regional persistence forecast uses the archive at verification day minus 30. The second adds the difference between that lag and day minus 37. The same cosine latitude scheme is used in both windows. HYCOM GOFS 3.1 experiment 93.0 supplies midnight snapshots paired to the same verification date at nearest continuously wet native centers within 10 km. Snapshot-to-daily representativeness remains a source of error.

A fixed buoy and a virtual current-driven drifter take point readings. The drifter uses one Euler displacement per day and snaps to the closest eligible point. An idealized satellite observes a 32 km radius spatial average. A two-depth sampler is scheduled every tenth day, with a 10 m reading recorded when available. Its surface reading informs the decision. A ship report arrives after the daily deadline. A mobile platform moves at most 35 km per day and either chooses a random reachable site or maximizes current absolute contrast sensitivity. Forecast-directed movement does not learn from the withheld temperatures. The same simulated reference offset is subtracted from timely observations. We intersect the −3 to 35 °C box with simultaneous marginal Gaussian intervals and propagate necessary bounds from the footprint average. The marginal relaxation can leave wider intervals than a full linear program.

### Data and code availability

The research branch contains figure source arrays, protocol hashes, analysis scripts and a mathematical supplement. Phase 10A adds native ETOPO1 bathymetry, HYCOM and GLORYS12 fields, same-date nearest-native product diagnostics, and a public-input budget replay. NOAA OISST fields were read from the historical project cache. HYCOM subsets are indexed by URL and digest. The original frozen forecast cache is needed for full regeneration. The published Phase 10 results and Phase 10A catalogue replay keep their separate provenance and endpoint tables. No new measurements passed the independent platform gate.

## References

Patton, A. J. Volatility forecast comparison using imperfect volatility proxies. Journal of Econometrics (2011). doi 10.1016/j.jeconom.2010.03.034.

Buccheri, G., Renò, R. and Vocalelli, G. Taking advantage of biased proxies for forecast evaluation. Journal of Econometrics (2025). doi 10.1016/j.jeconom.2025.106068.

Donoho, D. L. Statistical estimation and optimal recovery. Annals of Statistics (1994).

Elfving, G. Optimum allocation in linear regression theory. Annals of Mathematical Statistics (1952).

Howard, S. R., Ramdas, A., McAuliffe, J. and Sekhon, J. Time-uniform, nonparametric, nonasymptotic confidence sequences. Annals of Statistics (2021).

Garivier, A. and Kaufmann, E. Optimal best arm identification with fixed confidence. Proceedings of Machine Learning Research 49 (2016).
