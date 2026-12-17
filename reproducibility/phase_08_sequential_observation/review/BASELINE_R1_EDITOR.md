# Reviewer 1

## Review setup

Independent simulated desk review. The assigned emphasis is international scientific significance, narrative and proportionate claims. I used the five criteria in the local Nature reviewer skill and the relevant remote sensing and physical-process checks.

- **Manuscript** `d6b1608b26db8066437f5ac45bfaa3e4cfa9d28c`, `reproducibility/phase_08_nature_skills/`. I read the seven-page PDF, Markdown, captions, article figures and companion atlas.
- **Supplement and numerical evidence** `0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6`, `reproducibility/phase_07_robust_identifiability/`, including the inherited Phase 6 sources linked from that package.
- **Equal-budget evidence** `d08b40d1377d9c5e6180eddcf676be59b42d45fc`, `reproducibility/equal_observation_budget/`, including the protocol, implementation and released results. I assessed the archived outputs and replay receipt. Full input-level regeneration requires the historical archive listed in the study README. I used the supplied bibliography and published abstracts for comparison. Priority across the wider literature remains unassessed.

## Overall assessment

The strongest result is a clean negative finding. On 167 archived dates across four held platforms, the OISST–AMSR2 separation exceeds the sum of two transported RMS allowances by 0.665 °C. Under the same target support and weighted metric, no field can satisfy both allowances. This is a substantive finding about the specified historical calibration. The paper then shows how a ranking can remain unresolved even when the budgets are compatible. Its exact decision frontier applies when the bias and aggregate variance of the paired score are certified. The archive does not supply those certificates. A focused methods paper can make a credible case with this distinction. A case for outstanding and far-reaching importance still needs evidence that the distinction changes an actual evaluation decision under independent observation.

## Readership and major strengths

- Ocean forecasters and Earth-observation validation teams would use the compatibility check to decide whether a reference budget learned in one setting can be applied to a new observing footprint. The distinction between geometric compatibility and sign identification is intelligible beyond oceanography.
- Applied statisticians and observing-system designers would be interested in the cost of abstaining when the quantity of interest is a weighted forecast score. The closed-form frontier gives interpretable trade-offs for a stated uncertainty class. The same-site comparison in Fig. D isolates an inference trade-off at six synthetic cost units, and the missing-data stress case shows where the guarantee ceases to apply.
- The authors retain informative negative results. Overlapping one-axis checks provide limited evidence about joint transport. The raw heat-budget association loses its positive sign after seasonal adjustment, and the four primary regional transfers remain inconclusive. The equal-budget archive also reports unavailable reference-based error rates explicitly.

## Assessment against the five criteria

| Criterion | Assessment |
| --- | --- |
| Originality | The particular shelf audit, the forecast-specific application of the moment frontier, and the side-by-side empirical and geometric diagnostics form a distinctive combination within the supplied sources. The underlying moment and coupling tools are classical. Forecast ranking with biased proxies already has an SST precedent. |
| Scientific importance | The failed budget has a concrete consequence for model verification on this shelf. The statistical conclusion has broad potential. The observations establish one failure on a selected historical support and supply no independently confirmed gain in ranking reliability. |
| Interdisciplinary readership | The question travels to fields that score forecasts against imperfect or partly shared measurements. The current case is strongest for ocean, remote sensing and applied statistics readers. The broader operational implication requires evidence from an independent monitoring design or a clearly scoped demonstration in a second setting. |
| Technical soundness | The triangle-inequality diagnostic is decisive conditional on its inputs. The theorem identifies its uncertainty class and has constructive witnesses. The calibration-to-rank bridge requires a physically specified target, a support audit and certified score moments. A held platform identifier does not establish that the platform was excluded from the products or their calibration. |
| Readability for nonspecialists | The question in the title and the abstract's opening are accessible. The reader encounters unnamed forecasts and an undefined target scale before the main distinction is explained. The two axes of Fig. A represent different quantities, and the evidence chain becomes hard to follow once the main text turns to physics, regional transfer and cold intervals. |

## Major Concerns

### R1-M1. Specify the physical target and the supported ranking question on page 1

**Severity** Major. **Blocking** No for the bounded historical incompatibility and conditional theorem. **Scope** Central narrative and estimand.

**Claim pointer** Abstract and “A joint holdout rejects the transported budget,” p. 1, especially the first paragraph. Fig. A, p. 2, and Discussion, p. 6.

**Evidence pointer** `phase_07_robust_identifiability/configs/PROTOCOL.json`, `anchor.target` and `anchor.match`. `phase_07_robust_identifiability/ROBUST_IDENTIFIABILITY_THEORY.tex`, §§1–2. `phase_06_scientific_breakthrough/results/anchor_holdouts.csv`, original row and one-axis folds. Companion Fig. 4 and its legend. `equal_observation_budget/results/compatibility.csv`, `phase4_held_replay` and `pooled_budget_support`.

**Concern and resolution** On first reading, “forecast ranking” could refer to grid-scale shelf water, an instantaneous station reading, or agreement with one chosen product. The main text introduces generic forecasts before naming the substantive comparison and the larger regional tests later use a different pair. State the 30-day EOF–AR/ExtraTrees pair, sign convention, target time, depth and spatial averaging, and the weighting of the support used for the RMS check. Give the weighted squared-loss contrast in the main text and explain in ordinary language why proxy errors at places where the forecasts disagree matter more. Describe the fourteen “passes” as satisfying a necessary compatibility inequality on overlapping diagnostic splits. Bring the support map and the failed strict-window comparison from companion Fig. 4 into the main evidence chain, and label Fig. A's temperature diagnostic and its hypothetical score guarantee as separate quantities. The conditional result should be interpretable by a reader who has seen neither the earlier phases nor the supplement.

### R1-M2. Make the advance over existing biased-proxy forecast evaluation explicit

**Severity** Major. **Blocking** No for the finite historical example or the conditional result. **Scope** Originality and international significance.

**Claim pointer** “A sharp conditional declaration rule,” p. 2, particularly the comparison with refs. 1–5. Discussion, p. 6.

**Evidence pointer** `phase_08_nature_skills/citations/VERIFIED_REFERENCES.json`, entries `moment` and `biased-proxies`. `phase_07_robust_identifiability/ROBUST_IDENTIFIABILITY_THEORY.tex`, Theorem 1 and closing scope paragraph in §2. `phase_07_robust_identifiability/JOINT_DISTRIBUTION_SHIFT_THEORY.tex`, §§1–2. [Bertsimas and Popescu](https://doi.org/10.1137/S1052623401399903) · [Buccheri, Renò and Vocalelli](https://doi.org/10.1016/j.jeconom.2025.106068)

**Concern and resolution** Bertsimas and Popescu provide a general route to sharp moment inequalities. Buccheri and colleagues explicitly study recovery of latent forecast rankings from biased proxies and include a Niño 3.4 SST application. The manuscript's brief statement that proxy work motivates a separate score understates that overlap. Explain the difference in estimand, conditions and output. Here, the contribution is a compatibility diagnostic under a transported joint budget and an exact risk and abstention frontier for a deterministic symmetric threshold given certified aggregate bias and variance. Specify what an evaluator can do with those results that a proxy-reliability calculation alone leaves unresolved. If a comparative performance claim is added, evaluate the applicable published proxy approach on the same frozen forecast pair, support and independent reference. State ahead of time which assumptions qualify the comparator and where the comparison becomes inconclusive. The two-class Fréchet example explains a possible failure and gives no measurement of the mechanism's prevalence.

### R1-M3. Include the real-observation budget result with its unresolved reference denominator

**Severity** Major for a claim that the method accelerates reliable rankings. **Blocking** No for the present bounded conditional paper. **Scope** New evidence in the common packet and the proposed empirical contribution.

**Claim pointer** Abstract's equal-cost statement, “Error control trades off against useful decisions,” pp. 3–5 and Fig. D. The released archival comparison is absent from the frozen manuscript.

**Evidence pointer** `equal_observation_budget/protocol.json`, `comparison`, `strategies`, `reference` and `hypothesis_acceptance`. `experiment.py`, `freeze`, `exact_path` and `block_reference`. `results/budget_curves.csv` and `results/paired_differences.csv`, platform design, full support, primary box, cap 16. `results/reference.csv`, `results/by_platform.csv` and `results/box_checks.csv`.

**Concern and resolution** At 49 revealed readings, the four-platform mean width was 6.662 °C² for the width-priority rule, 10.705 for random order and 10.351 for product disagreement. The primary box is separable and each reading has the same cost, so selecting the largest contributions to width optimizes that objective by construction. The increase in zero exclusions at that budget is driven by H03, with 18 days in one two-month block. All four platform references and the pooled reference fail the stability gate. One development-derived box also fails on four of 209 held readings. Present the width reduction, archival zero exclusions, box violations and unavailable reference-based error rates together. Treat the study as retrospective masking of already quality-screened station temperatures, with ordering frozen for this replay. The costs count readouts only.

**Resolution test for a broader claim** In new intact platform and calendar groups, freeze the target, loss weights, box or certificate, one primary partial budget, comparators, and site-day eligibility before observing held temperatures. Give all strategies the same candidate opportunity and reference measurements, and collect a complete independent reference on the declared evaluation support. Require resolved reference directions under prespecified, dependence-aware rules in enough independent evaluation units to estimate both endpoints. Size the study on the number of resolved units and the anticipated abstention rate. Claim better early decisions only if paired block-aware intervals support higher confirmed correct-declaration rates against both comparators and their simultaneous upper limits rule out an increase in wrong-declaration rate. Fix the error budget and inference for the prespecified comparisons before release. If reference counts are inadequate, report the direction comparison as unresolved. A box failing on unrevealed coordinates in the audit invalidates box-based decisions that depended on those coordinates.

### R1-M4. Evidence for a transferable physical ranking remains incomplete

**Severity** Major for a physical or transferable claim. **Blocking** No for the bounded conditional paper. **Scope** Independent target support, mechanism and application.

**Claim pointer** “A wider physical diagnostic constrains interpretation,” pp. 2–3 and Fig. B; “Expanded retrospective regional tests remain inconclusive,” pp. 5–6 and Fig. E; Discussion, p. 6.

**Evidence pointer** `phase_07_robust_identifiability/results/physics_sensitivity.csv`, `results/regional_scores.csv`, `configs/PROTOCOL.json` (`anchor`), `INDEPENDENT_OBSERVATION_REPORT.md` and `PROSPECTIVE_READINESS.md`. `equal_observation_budget/results/platform_support.csv` and `results/coverage_gaps.csv`. `phase_07_robust_identifiability/JOINT_DISTRIBUTION_SHIFT_THEORY.tex`, §2.

**Concern and resolution** The seasonal density profile is a reanalysis diagnostic and the aggregate heat-budget proxies do not discriminate the hypothesized platform–state effect from changes in footprint, conditional moments or assimilation. The wider regional tests use OISST for lagged inputs and verification, leaving a physical ranking in the destination regions untested. The branch has no platform with documented exclusion from product assimilation, and no matched readings in September–October. Move the density, regional and cold-event detail behind the main argument unless a result changes it. Retain the explicit limitations on what each source represents.

**Resolution test for a broader claim** Use version-specific product-exclusion evidence, independent instruments with recorded depth, calibration and UTC, and a specified point-to-grid/overpass treatment. Preserve the frozen anchor's minimum of three held platforms and 30 dates as an eligibility floor, with an interval wholly beyond the prespecified ±0.10 °C² practical margin for a directional claim. The planned 60-day blocks also require enough distinct temporal support for meaningful dependence-aware intervals. If the intended contribution is a transport mechanism, freeze state definitions, require joint cell support and test the direction of the held budget change under prespecified coupling-only and conditional-shift alternatives. Missing cells, unverified independence, or failure of those hypotheses to make distinct held predictions leaves attribution unresolved. If operational evaluation is claimed, require authentic version and first-availability receipts at issue time. A second shelf with the same anchor protocol could test geographical reach.

## Minor Comments

### R1-m1. Put the certificate and error event next to the figure

**Severity** Presentation. **Scope** Theoretical reporting. **Blocking** No.

**Claim pointer** p. 2, “A sharp conditional declaration rule” and Fig. A(b). **Evidence pointer** `phase_07_robust_identifiability/ROBUST_IDENTIFIABILITY_THEORY.tex`, §2, Theorem 1 and the cutoff discussion.

**Required correction** Put the two-branch formula or a boxed statement of the theorem in the main text. Include `t > B`, distinguish a false declaration at a true tie from a wrong direction at nonzero contrast, and identify the 5% risk level in Fig. A(b) as a bound for one specified score and threshold. Make the units of `B`, `V` and the Fig. A(b) standard deviation explicit.

### R1-m2. Make the evidence paths usable from the paper

**Severity** General. **Scope** Reproducibility and navigation. **Blocking** No.

**Claim pointer** Data availability, p. 7. **Evidence pointer** `phase_08_nature_skills/MANUSCRIPT.md`, Data availability, and `equal_observation_budget/README.md`, reproduction section and `results/replay_verification.json`.

**Required correction** Cite immutable versions for the main figures, proofs and equal-budget materials alongside their data paths. When incorporating the replay, identify which summaries are publicly inspectable and the historical inputs a reader needs to reproduce the full run. The clean replay receipt documents execution against that archive.

## Technical failings and recommendation

I found no fatal gap in the narrow claim that this pair of transported RMS allowances fails on the declared historical support, or in reporting the theorem with its stated conditions. R1-M1 and R1-m1 require correction to make that case unambiguous. R1-M3 and R1-M4 identify the gates that the archive cannot pass for a higher-level claim.

I recommend major revision before seeking broad interdisciplinary review. The present evidence supports a focused ocean-verification and statistical methods paper built around the failed budget, the exact conditional rule and the qualified equal-budget replay. For a stronger general-interest case, prioritize an independent study showing that the new diagnostic or observation strategy changes a useful, reference-confirmed evaluation decision.

## Risk / unsupported claims

The available materials leave the mechanism of the joint failure, the latent shelf winner, the wrong-declaration rates of the archival policies, first-issue operational validity and generalization to independent regions unestablished. The conditional error frontier, temperature-box width reduction and synthetic coverage describe their respective stated settings.
