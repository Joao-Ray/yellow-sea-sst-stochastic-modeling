# Reviewer 1

**Scope** Independent simulated assessment of the Phase 7 manuscript at commit `0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6`, its figures, proofs, protocol, code and data. Unless a Phase 6 path is given, evidence pointers are relative to `reproducibility/phase_07_robust_identifiability/`.

## Overall assessment

The joint Yellow–Bohai holdout provides an exact incompatibility result on its realized common support. The moment theorem gives a sharp false-sign bound and correct-declaration bound for a fixed score under stated bias and aggregate-variance caps. The manuscript leaves the link between these results unmeasured. For the held shelf there is no compatible, independently calibrated uncertainty set to project onto the forecast contrast, so the analysis cannot tell the reader whether learning a useful ranking is possible for that case.

## Who would be interested in the results, and why

Forecast verification researchers, ocean observing teams and environmental monitoring groups face similar decisions when their evaluation products change with instrumentation or sampling. The case could help these readers decide which additional observations would let them make a meaningful comparison and when abstention is warranted. That implication would be more concrete with a contrast-specific field example.

## Major strengths

- The triangle-inequality rejection on matched support does not require a bootstrap p value for the realized gap. The one-axis results are presented as overlapping diagnostics.
- The strict-tail supremum, least-favourable tie and point mass at the abstention boundary are handled explicitly. The distinction between zero guaranteed power and nonzero scenario performance is substantive. The two-way coupling proof also gives a clear constructive limit to what fixed margins can establish.
- The regional analysis aggregates whole days spatially before resampling. It keeps the exploratory local fit and historical cold-event replay visibly separate from primary transfer and prospective evidence.

## Major Concerns

### R1-M1. The field diagnostic cannot certify the forecast contrast

- **Severity** Major
- **Blocking** Yes
- **Criterion** Technical soundness and scientific importance
- **Claim pointer** `MANUSCRIPT.md` lines 5–19 and 47–51, Figure A
- **Evidence pointer** `ROBUST_IDENTIFIABILITY_THEORY.tex` lines 6–29 and 84–98, `JOINT_DISTRIBUTION_SHIFT_THEORY.tex` lines 42–64, `configs/PROTOCOL.json` lines 8–14, `source_data/README.md` line 6, Phase 6 `results/anchor_holdouts.csv` row `original` and `scripts/anchors.py` lines 62–108.
- **Concern and scientific consequence** The 3.066 °C separation excludes every common field within the transported radii that sum to 2.401 °C on that support. The result supplies neither an admissible replacement radius nor a bound on the projection of product error onto forecast disagreement. The transport theorem concerns a conditional second moment for a specified error. Product separation involves both products’ errors and their cross moment. Even a sizable common error can cancel in the separation while affecting the forecast contrast. The missing survey rows and unresolved assimilation independence leave the manuscript without a field estimate of the directional bias or an envelope for the variance of the weighted score across dates and products. This blocks the proposed link from the shelf result to an empirically usable decision procedure. The conditional proofs stand on their own.
- **Resolution test** Fix one field contrast and target support. Show how independently matched validation or explicit physical constraints yield a nonempty uncertainty set and bound its projection onto this contrast. Show how the aggregate variance cap covers the dependence in that same score. A worked calculation may legitimately yield abstention. If certification remains unavailable, frame the field result as a falsification of a particular transported budget and state the limits of the method’s demonstrated importance under that framing.

### R1-M2. The primary network result compares two rules on the same layout

- **Severity** Major
- **Blocking** No
- **Criterion** Technical soundness
- **Claim pointer** `MANUSCRIPT.md` line 35, Figure D and `CAPTIONS.md` lines 15–17.
- **Evidence pointer** `results/network_layouts.csv`, `cost=6` rows for `directional` and `robust`, the corresponding `correlated_shift` rows in `results/network_operating.csv`, and `scripts/network.py` lines 85–105 and 135–178.
- **Concern and scientific consequence** At the primary six-unit budget, the two methods place the same surface observations at sites 0, 1, 3, 4, 5 and 6. The reported jump from 81.95% to 100% coverage combines a change in gain with an interval from a different risk rule. Using the frozen draws and applying the same two-law moment cutoff to the nominal gain, I obtain 100% coverage, width 0.944 °C² and 46.68% correct declarations. The mixture gain gives 100%, 0.933 °C² and 47.23%. This supports a modest gain improvement at the common risk criterion. The larger reported contrast shows the operating cost of the change in interval rule. Coverage here is marginal over simulated fields and observations, since the moment cap is on the prediction error with random truth. It places no stated requirement on coverage within a particular shelf state or effect stratum.
- **Resolution test** Compare layouts with common gain and coverage rules, then compare gains on common layouts at an equal risk level. State which claims concern marginal coverage and report any state-specific comparisons as empirical unless backed by corresponding conditional moment bounds. Keep the MNAR result as a failure outside the model.

### R1-M3. Planning power and the practical-effect gate refer to different hypotheses

- **Severity** Major
- **Blocking** No
- **Criterion** Technical soundness
- **Claim pointer** `MANUSCRIPT.md` lines 29–33 and 39–43, Figures Cc and E.
- **Evidence pointer** `scripts/statistical_validation.py` lines 65–76, `results/power_horizon.csv` for 1,095 days at the inherited variance scale, `configs/PROTOCOL.json` lines 43–48, and `scripts/regions.py` lines 70–80 and 112–114.
- **Concern and scientific consequence** The 9.5% and 80% planning probabilities use a two-sided test against zero. The regional gate requires an interval wholly beyond ±0.10 °C², with Holm adjustment applied to zero-null p values. At a true effect of 0.10 °C², the effect is on the boundary of the practical null. An 80% probability of clearing that boundary would conflict with a 5% valid practical-null test. Also, putting a pointwise margin requirement after Holm tests of zero does not by itself establish family-wise control for practical-null claims. All four primary intervals include zero, so the recorded inconclusive result holds.
- **Resolution test** Label the existing calculation as zero-null power. For planning claims about practically relevant wins, state the practical effect null and assess power at plausible effects beyond the margin under a dependence model for that score. Use tests of the margin with a family-wise procedure or simultaneous intervals if a family-wise practical claim is intended.

### R1-M4. Calendar-block intervals need an inferential population

- **Severity** Major
- **Blocking** No
- **Criterion** Technical soundness
- **Claim pointer** `MANUSCRIPT.md` line 41, Figure E and the primary 2024 and 2025 comparisons.
- **Evidence pointer** `scripts/regions.py` lines 70–80 and 93–110, `source_data/regional_daily_loss.csv`, and `results/regional_scores.csv`.
- **Concern and scientific consequence** Each analysis resamples one annual sequence of daily losses using uniformly selected circular blocks. This preserves short-range and spatial dependence within the blocks. It can also change the mix of seasons in an annual replicate. The paper needs to specify the population for which these intervals are intended and justify the dependence and seasonal assumptions on the score series. The annual means on the fixed wet support are directly observed OISST summaries. Guidance about other years needs additional assumptions. A check with 30-, 60-, 90- and 120-day blocks on the supplied daily loss series still leaves zero in all primary intervals. This supports the current inconclusive reading while leaving the longer-term sampling interpretation unresolved.
- **Resolution test** Define whether the estimand is the finite archived calendar mean or an expectation over other weather realizations or years. If using the latter, justify or model the within-year structure, preserve season weights where appropriate and show the sensitivity of the practical decisions to the dependence treatment. Keep the local result exploratory.

## Minor Comments

### R1-m1. Qualify the zero-guarantee statement in Figure C

**Severity** Minor. **Criterion** Readability for nonspecialists. **Affected element** Figure C caption. **Evidence pointer** `CAPTIONS.md` line 13, `scripts/figures.py` lines 104–115 and `results/decision_pareto.csv`. The zero analytic lower bound applies to the risk range drawn in panel a. Panel b includes thresholds below 0.20 °C², for which the table records positive lower bounds. Attach the zero-bound sentence explicitly to panel a.

### R1-m2. Specify which association changes in Figure B

**Severity** Minor. **Criterion** Readability for nonspecialists. **Affected element** `MANUSCRIPT.md` line 25 and Figure Bc–d. **Evidence pointer** `scripts/statistical_validation.py` lines 137–155. Identify the unadjusted and anomaly estimates as Spearman rank correlations and say whether the omitted year was removed from the association alone or also from the climatologies. Here the code computes the anomalies first and then deletes one year from the association.

## Technical failings to address before the case is established

R1-M1 leaves the shelf forecast decision unidentified by the supplied evidence. R1-M2 requires a common coverage criterion before effects can be attributed to observing layout or gain. R1-M3 and R1-M4 limit how the retrospective contrasts and power analysis can inform a practical decision on a new record.

## Assessment against Nature-style criteria

- **Originality** The application combines a well-posed moment calculation and a fixed-margin coupling argument with a concrete ocean calibration failure. The ingredients are classical and the holdout is inherited. The supplied paper makes a case for a specific synthesis more readily than for a new general inference technique.
- **Scientific importance** Verifying forecast rankings under changing measurement practices matters across environmental forecasting. The shelf example demonstrates one incompatibility clearly. The practical effect on monitoring choices or on the range of admissible rankings remains unmeasured in the field.
- **Interdisciplinary readership** The triangle-inequality result and the cost of abstaining have immediate meaning for people who rely on changing observational networks. The current excursions into density diagnostics, regional transfer and extreme-event intervals disperse that thread.
- **Technical soundness** The two principal conditional arguments are supported by their proofs. The realized holdout falsification and the inconclusive primary OISST comparisons are supported by the packet. The moment certificate and the transport mechanism on the actual shelf remain unresolved.
- **Readability for nonspecialists** The initial comparison of the observed gap with the budget is accessible. Introduce the forecast score as one weighted difference in squared errors, explain which data would bound its mean error and sampling variability, and state what an abstention would mean for the user of the forecast.

## Recommendation posture

Major revision before a strong Nature-style case. The conditional results and the empirical budget falsification can support a narrower methodological paper. To make the broader forecast-verification case, the critical addition is a field example that traces the data through defensible uncertainty constraints to a decision or a quantitative reason to abstain.
