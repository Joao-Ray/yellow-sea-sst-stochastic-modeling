# Reviewer 2

Simulated review of the Phase 7 manuscript at commit `0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6`, with emphasis on physical oceanography, remote sensing, observational independence and regional transfer. Phase 7 paths below are relative to `reproducibility/phase_07_robust_identifiability/`.

## Overall assessment

The strongest empirical result is the incompatibility of two transported RMS calibration limits on the designated Yellow–Bohai sample. The strongest methods result is the calculation of when a comparison can safely declare a winner given bounds on bias and dependence. The paper draws a useful distinction between these questions. Its environmental contribution would be substantially clearer if it demonstrated how a physically matched observing system constrains the particular forecast contrast. The reanalysis section shows seasonal stratification, the monthly association is sensitive to seasonal adjustment, and the regional tests leave sizeable advantages plausible in either direction.

## Who would be interested in the results, and why

Ocean forecast verification teams and satellite product developers would be interested in the possibility that apparently acceptable calibration checks cease to apply when platform and calendar support change jointly. Observing network designers would care about how colocated instruments and repeat sampling constrain a forecast comparison. Researchers evaluating forecasts against imperfect references in other fields could use the same distinction between product agreement and the ability to establish a ranking.

## Major strengths

- The worked Yellow–Bohai example illustrates a falsifiable check. The joint distance exceeds the sum of the two proposed radii by about 0.665 °C on the held sample. The manuscript and the coupling proof both state that the overlapping summaries leave the cause of the excess unresolved. `MANUSCRIPT.md` lines 7–11, Figure A, `JOINT_DISTRIBUTION_SHIFT_THEORY.tex` lines 42–64.
- The regional test freezes boxes and dates, retains a wet mask defined from earlier years, resamples area-weighted daily losses and reports multiplicity adjustment. The 2025 Mediterranean local fit is clearly identified as exploratory. `configs/PROTOCOL.json` lines 43–48, `scripts/regions.py` lines 26–43 and 89–115, Figure E.
- The TEOS-10 section preserves native support, and the paper reports the reversal of the raw monthly association after seasonal adjustment. This is appropriate caution for two reanalysis sections and a three-year monthly record. `scripts/density_section.py` lines 44–78, `results/physics_sensitivity.csv` rows 2–8, Figure B.

## Major Concerns

### R2-M1 [data-resource-quality]

- **Severity** Major
- **Blocking** Yes
- **Criterion** Technical soundness and scientific importance
- **Claim pointer** The central proposition concerns when observations can identify the direction of a ranking for a common ocean temperature target. The proposed rule requires a certified bound on the mean error of the actual score and on its aggregate variance. `MANUSCRIPT.md` lines 15–19 and 47–51.
- **Evidence pointer** `ROBUST_IDENTIFIABILITY_THEORY.tex` lines 6–29, `configs/PROTOCOL.json` lines 8–14, `source_data/SURVEY_METADATA.json` line 47, and `logs/data_access.json` lines 22–30. The inherited joint diagnostics use a 20 km and 3 h collocation filter and average by platform within day and then across days. See `../phase_06_scientific_breakthrough/scripts/anchors.py` lines 20–43 and 62–107.
- **Concern** The nightly microwave footprint, daily blended analysis and point observation each see different spatial, temporal and depth averages. A grand RMS budget for one collocation weighting gives no demonstrated bias bound for the forecast-disagreement-weighted contrast on its target support. Even colocated products can share errors from reused observations. The candidate cruise supplies only publisher metadata in the packet. It spans April 12–28, 2023, and one identified platform, below the registered three-platform and 30-date minimum. Its version-specific exclusion from the product inputs has yet to be documented.
- **Why it matters** The held product discrepancy can reject the proposed simultaneous limits. The study still lacks a field example that certifies the score or quantifies how much matched observing support would suffice for a real comparison.
- **Resolution test** Define the target temperature, depth, footprint and time averaging and map each input to it. On fixed common support, show how the product error projects onto the forecast contrast using the forecast-disagreement weights. Estimate or bound bias and aggregate dependence using matched, version-audited observations on separate platform and time blocks. A certified field example could legitimately end in abstention. If such calibration remains unavailable, make the applied scope a test of incompatible product budgets and frame the declaration result throughout as conditional methods.

### R2-M2 [statistical-rigor]

- **Severity** Major
- **Blocking** No
- **Criterion** Technical soundness and scientific importance
- **Claim pointer** The four OISST tests do not establish a directional regional transfer advantage for the frozen model pair. `MANUSCRIPT.md` lines 39–43 and Figure E.
- **Evidence pointer** `configs/PROTOCOL.json` lines 43–48, `scripts/regions.py` lines 46–56 and 70–114, `source_data/regional_daily_loss.csv` and `results/regional_scores.csv` rows 2–3 and 8–9.
- **Concern** The target-region OISST appears in both lagged inputs and verification, and the design measures transfer of two fixed model fits across locations within that analysis. It leaves transfer of the observation calibration and the ranking against a physical reference untested. The four intervals include practically important effects of both signs. Calendar-block resampling preserves within-day dependence, but the 60-day circular bootstrap also lets a resampled year overrepresent individual seasons. The supplied daily losses suggest this could matter. In the Kuroshio Extension in 2024, the direct comparison averages +5.47 °C² in January and −12.35 °C² in October, while the annual estimate is −1.67 °C².
- **Why it matters** The grid cell count describes spatial coverage. Repeated seasons, product comparability and temporal dependence govern how far an annual ranking can transfer. The reported tests provide no equivalence result and no support for a mechanism behind the contrasting regional means.
- **Resolution test** Retain the frozen annual test and describe explicitly the use of local OISST lags, the scope of the product-based target, and the size of plausible effects. Report seasonal contributions and a clearly labeled exploratory sensitivity that preserves seasonal weighting. Further claims about calibration transfer would require matching the observational target across regions and auditing product dependencies.

### R2-M3 [mechanism-evidence]

- **Severity** Major
- **Blocking** No
- **Criterion** Technical soundness and interdisciplinary readership
- **Claim pointer** The density contrast is consistent with late-summer stratification, and the changed monthly correlation is presented as evidence against a stable positive association with the product-switch contrast. `MANUSCRIPT.md` lines 21–27 and Figure B.
- **Evidence pointer** `configs/PROTOCOL.json` lines 31–34, `scripts/statistical_validation.py` lines 122–159, `results/physics_sensitivity.csv` rows 2–9, and `../phase_06_scientific_breakthrough/scripts/real.py` lines 212–277.
- **Concern** The deletion test drops a year from the already computed anomalies. Remaining anomalies can still use that year's months in their reference means. January and December have only two observations each in the full record, leaving one comparison year for those months in the original adjustment. The tendency also combines a monthly surface temperature change, a surface transport proxy and regional heat flux scaled by mixed-layer depth. The product-switch mean uses the available retrieval footprint within that regional mask. The two density snapshots provide physical context for stratification but cannot connect that stratification to this varying observation footprint or close the budget.
- **Why it matters** The raw association is clearly sensitive to the chosen adjustment. These comparisons cannot tell whether the residual relationship is a persistent feature, a seasonal artifact of the observation footprint, or a response to a particular physical process.
- **Resolution test** Describe the deletion precisely and report the number of years contributing to each month's reference. With the existing evidence, present the sign reversal as sensitivity to seasonal adjustment. To support recurrence, repeat the analysis with a disjoint climatology and matched support. To support a physical attribution, establish a budget on that same support and use independent hydrography to test competing processes.

### R2-M4 [novelty-significance]

- **Severity** Major
- **Blocking** No
- **Criterion** Originality and scientific importance
- **Claim pointer** The manuscript presents a sharp decision frontier and a sharp fixed-margin coupling result as complementary contributions to forecast verification. `MANUSCRIPT.md` lines 9–19 and 49, with references at lines 57–61.
- **Evidence pointer** `JOINT_DISTRIBUTION_SHIFT_THEORY.tex` lines 5–40 uses Fréchet bounds, and `ROBUST_IDENTIFIABILITY_THEORY.tex` lines 48–82 describes the classical moment inequalities and the scope of symmetric threshold rules.
- **Concern** The proofs identify where classical tools apply, while the main text gives little comparison with the cited work on moment inequalities, validation under shift and biased forecast proxies. The source packet establishes the construction and its conditional scope. It leaves the advance over those comparison classes underexplained.
- **Why it matters** The broad contribution depends on whether the two results change how researchers decide which observations to gather, what comparison to trust, or when to abstain.
- **Resolution test** Explain what assumptions and outputs each closest cited approach has and identify the specific diagnostic or decision available here. A worked forecast comparison with realistic bounds would let readers assess whether that difference matters in practice.

## Minor Comments

- **R2-m1 [writing-clarity]** **Severity** Minor. **Affected element** Reported median residual. **Evidence pointer** `MANUSCRIPT.md` line 25 and `source_data/physical_monthly_diagnostics.csv`, column `residual_proxy`. **Issue** The reported 0.141 °C/day is the median absolute residual. The signed median is about −0.124 °C/day. **Required correction** Name the absolute statistic explicitly.
- **R2-m2 [figures-and-tables]** **Severity** Minor. **Affected element** Figure E's local fit labels. **Evidence pointer** `scripts/regions.py` lines 46–67 and 94–101, `scripts/figures.py` lines 170–182, and `CAPTIONS.md` line 21. **Issue** The local models also use per-cell standardization. **Required correction** Define both exploratory modes in the legend, specifying training region and where their scaling parameters are estimated.

## Technical failings that need to be addressed before the case is established

R2-M1 is the blocking field-evidence issue. The temperature target and product operators require an explicit mapping to the scored forecast contrast. An applied certification claim requires independent matched observations or a credible external error envelope that covers this target, weighting and dependence. The supplied evidence establishes the compatibility rejection and the conditional result.

## Assessment against Nature-style criteria

- **Originality** Applying the same two-stage logic to calibration compatibility and ranking identifiability is a promising synthesis. The incremental advance over the closest cited methods is underdeveloped.
- **Scientific importance** The observed failure is concrete and matters for shelf SST verification. The wider scientific case remains limited by the absence of field calibration of the decision rule and by the uncertainty of the regional tests.
- **Interdisciplinary readership** Forecast evaluators and observational scientists across several domains could recognize the design problem. A worked example connecting a measurement choice to a decision would make that relevance tangible.
- **Technical soundness** The common-support inequality has a clear basis. The threshold formula and simulations are conditional on declared assumptions. Mechanistic attribution, independent sea-temperature performance and operational transfer remain unresolved.
- **Readability for nonspecialists** The opening intuition and Figure A aid comprehension. Define RMS, the temperature target and the difference between calibration in °C and the forecast loss contrast in °C² at first use. A brief example of how forecast-disagreement weights turn a temperature error into a ranking error would connect the empirical and theoretical sections.

## Recommendation posture

The supplied manuscript makes a credible conditional methods case and documents a regional calibration failure. The broader empirical claim remains unestablished. I would reassess a revision that either demonstrates a support-matched field application or centers the paper on the proved conditions and the specific observed incompatibility, with a clearer comparison to prior methods.
