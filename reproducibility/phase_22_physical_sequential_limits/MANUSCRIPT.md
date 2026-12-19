# When Can Ocean Forecast Rankings Be Trusted Under Persistent Measurement Uncertainty?

## Abstract
An uncertain verifying temperature can change the preferred forecast even when both forecasts remain fixed. We projected physical error sets onto squared-loss differences and replayed two simple forecasts in three seas. On the Yellow–Bohai grid, 320 of 329 days retained a decision under a hypothetical cellwise error allowance of 0.1 °C, compared with 322 under a common offset. In a separate standardized Gaussian experiment, restricting information to affordable observation sequences narrows the cost bounds. At a residual correlation cap of 0.03 the minimum hard budget lies between 151 and 175 design units. No instrument comparison yet maps the regional measurements to this cap.

## Verification defines the question
A forecast score depends on which temperatures are allowed to represent the target. A satellite pixel, drifting profile and bulk sensor differ in support. Historical changes of verifier may also change the available mask or estimator. An archived one-day regional RMSE improvement therefore cannot establish the sign of a gridded loss difference thirty days ahead. We freeze forecasts and support before changing the verifier.

## Physical uncertainty reaches the decision through a signed projection
The loss gradient is twice the weighted forecast difference. Common errors cancel where forecast differences have opposite signs. Cellwise errors can align with both signs. Supplement I specifies the calibration, response and displacement terms entering this projection. A measured profile can constrain a vertical derivative, but the allowed depth error still requires a pressure or deployment record. The day-specific tolerable radius is the excess absolute loss above the decision margin divided by the relevant support slope. A small slope can permit a large radius without implying that the verifying product is accurate.

## Historical sensitivity
We read the three archived 2024 SST grids, using the Phase 21 boxes (117–126° E, 32–41° N; 142–160° E, 32–40° N; 0–8° E, 54–60° N). For target day t=38,…,366 set A=T(t−30), B=2A−T(t−37) and compare against T(t) with equal weights on common finite cells. B adds one seven-day increment, without scaling it to thirty days. A positive difference favours B. Require an absolute gap strictly above 0.1 °C² plus the support radius. Under a 0.1 °C box the Yellow–Bohai, Kuroshio Extension and North Sea counts were 320, 300 and 266. With the same bound on one daily shift they were 322, 303 and 270 (Fig. 1). With cosine-latitude weights the corresponding cellwise/common totals are 320/321, 297/306 and 265/271. A constant additive offset at all three dates cancels from both residuals. These are within-product sensitivity calculations. Overlapping windows and persistent gradients preclude interpreting the 987 rows as independent trials. The regional differences mix geography, mask, temporal variability and extrapolation error.

## When repeated purchases stop helping
We next ask a distinct design question. In the inherited normalized model a sign s is wrong when sθ≤0.1. We require at most 5% probability of any wrong sign and at least 95% correct calls for |θ|≥1.1. Ordinary and calibration readings cost one each, a simultaneous pair costs 2.5. A persistent intercept and bounded bias affect the levels. Unit residuals may correlate across time and channels. Even unlimited purchases cannot resolve some admissible worlds. The shared-null test in the audit excludes r at or above the exact root near 0.0459046. It does not establish feasibility below that root.

## The price of a reliable sign
For a fixed Gaussian pair of worlds a policy can only accumulate the conditional squared distance of a list it can afford. Simulating those increments from a scalar drift experiment gives an exact hard-budget result for that pair (T3). At a shared null both signs compete for one error budget (T4). We enumerate affordable counts at half-unit resolution. For an upper price, a single joint-mean test charges the actual far tail at the edge of the tie (T5). At r=0.03 this reduces the sufficient purchase count from 115 to 70. The hard-cap lower bound is 151 and the upper bound 175 (Fig. 2). The integrated expected-cost obstruction is 22.61 through budget 200 versus 2.81 for the earlier finite grid rectangle. This comparison concerns those two calculations alone. Existing independence bounds can be stronger. Hard and expected budgets have different optima.

## A failed assumption is observable in simulation
At 35 simultaneous purchases, the new threshold calibrated to r=0.01 produced 4.945% wrong calls at one boundary tie under the baseline factor law (Monte Carlo SE 0.153 percentage points). Raising the loading fraction to 0.10 without changing the rule raised that rate to 26.115% (SE 0.311 points, Fig. 3). Each estimate uses 20,000 simulated paths. The experiment illustrates the consequence of misspecification. It supplies no estimate of marine residual dependence.

## What an independent comparison must resolve
A prospective crossover would calibrate two thermometers against R1 and reserve R2 for a locked evaluation. Shared standards could leave an absolute offset unidentifiable. Five reset attempts could test logistics only. Separate confirmed deployments must quantify the residual covariance of the projected errors, reference uncertainty and missingness before any physical sampling recommendation.

## Ocean interpretation and limitations
Summer stratification can enlarge the effect of a depth offset. Front motion can make a clock offset consequential even when the instrument is precise. At the 40 dbar lower edge, 3 of 41 adjacent Argo 6990659 pairs admitted separate temperature and salinity retention fractions but no common fraction at allowances 1 °C and 0.1 salinity units. Those three pairs were about 48 hours apart and 6–29 km apart (conflicts.csv). Doubling both removed all three conflicts. Transport, sampling and unresolved mixing remain competing explanations. The proposed test in OCEAN.md requires simultaneous velocity, temperature, salinity and flux data. The analysis establishes a conditional route to ranking certification. It leaves field calibration and the general composite sequential optimum open.

## Data and methods
The parent archive at 3e14555 contains the Phase 21 numerical inputs, Phase 19 profile and Phase 20 classification code. See the audit for hashes and ../phase_22_unified_audit/REVIEW.md for the eight historical figure sources. For product context see Huang et al., Journal of Climate (2021), doi 10.1175/JCLI-D-20-0166.1. Argo GDAC data collection, doi 10.17882/42182. For best-arm context see Kaufmann, Cappé and Garivier, JMLR 17 (2016). Numerical methods, assumptions and failure rules are in Supplements I–II and STRESS.md. No new physical readings were acquired.

\newpage

## Figures
![](Fig1.pdf)

**Figure 1.** Days retaining a strict loss decision versus hypothetical temperature allowance. Only the verifying day is perturbed. Solid lines allow independent endpoint choices, dashed lines a common shift. Each curve uses 329 archived days.

![](Fig2.pdf)

**Figure 2.** Necessary and sufficient hard budgets for the standardized Gaussian experiment. Lower markers use the shared-tie count envelope. Upper markers use single-look designs. Only tested caps with both finite bounds are plotted.

\newpage

![](Fig3.pdf)

**Figure 3.** Simulated boundary-tie error at budget 87.5 across residual laws. Bars show ±1.96 Monte Carlo SE, not field uncertainty. The dotted line marks 5%. The OC probe uses 35 pairs. See STRESS.md for policy definitions.
