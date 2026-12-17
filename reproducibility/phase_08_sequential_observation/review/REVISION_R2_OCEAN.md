# Reviewer 2 | Revision mock review

I assessed the revised manuscript and traced its shelf claims through the archived aggregates, product masks, profile audit and analysis code. The evidence supports the stated retrospective and conditional conclusions. The strongest physical result is a falsification on the NOAA product grid. Recomputing the shelf totals gives 2,112 violations in 873,545 edge-days and 383 dates with at least one violation out of 731. The reported product incompatibility also follows from the archived matched-support RMS separation of 3.0660 °C and summed radii of 2.4015 °C. These are concrete limits on the particular constraints tested. [Native-grid counts](../results/physical_feasibility.csv) · [Matched-support calculation](../../equal_observation_budget/results/compatibility.csv)

## Assessment against Nature criteria

- **Originality** The combination of a directional decision problem with an observed example of a failed whole-field constraint is distinctive in the packet. The ingredients in optimal recovery and sequential inference are established.
- **Scientific importance** The work demonstrates why an impressive reduction in feasible width can offer little assurance about which forecast wins. The evidence establishes a specific constraint failure and a conditional decision result. The frequency and consequence of this problem for observation campaigns remain open.
- **Interdisciplinary readership** Ocean observing programmes, remote sensing researchers and experimental designers have a shared reason to care. Their assessment of a new measurement can depend on whether it resolves the disagreement between forecasts.
- **Technical soundness** The archive and native-grid totals check out. Practical attribution depends on holding the admissible field and information available to each policy fixed. Independent verification requires both a stable reference direction and reference data of documented provenance.
- **Readability for nonspecialists** The Summary explains the decision in accessible terms. The two uses of 49 and the phrase “independent reference direction” still ask readers to track distinctions with different consequences for confidence.

## Major concerns

### R2-M1 | A retrospective climatology is used as a pre-observation comparator

**Severity Major · Blocking No · Axis Technical soundness**

**Claim pointer** Methods says all methods see only the observed prefix. Figure 3d compares seven strategies on 15 August 2024, and the protocol specifies a pre-observation disagreement guide without held-target input. **Evidence pointer** The disagreement strategy loads an inherited 2023–2025 climatology. Its source code averages OISST and AMSR2 over all qualifying triple-product nights, with no cutoff at the replay date. That construction makes later data available to the ranking and permits the target date to enter where its triple mask qualifies. The packet does not establish the target date's contribution cell by cell. [Manuscript](../MANUSCRIPT.md#methods-and-availability) · [Replay code](../scripts/shelf_analysis.py#L141-L162) · [Inherited array mapping](../../phase_06a_figure_upgrade/scripts/prepare_data.py#L15-L21) · [Climatology construction](../../phase_05_manuscript/scripts/figures.py#L315-L334)

Use a guide constructed entirely from data available before the replay date and rerun this comparator, or label it as using retrospective side information. The existing result supports a descriptive replay of that comparator. A common historical information budget across all seven policies requires the corrected guide.

### R2-M2 | How much does the acquisition order contribute?

**Severity Major · Blocking No · Axis Experimental design**

**Claim pointer** Figure 3d and the associated 22.89 versus 3.43 °C² comparison. **Evidence pointer** I recomputed both interval types on both sets of 49 revealed cells using the released rows and caps. The loss-leverage order gives widths of 22.89 °C² with the box and 5.77 °C² with the cap. The coupled order gives 24.09 and 3.43 °C², respectively. Every interval spans zero. The replay date has zero cap violations, and the 2024 PSL and archived verification fields agree cell for cell. [Released values](../source_data/proxy_case.csv) · [Orders](../results/proxy_acquisitions.csv) · [Caps](../results/shelf_edges.csv) · [Date audit](../results/proxy_case.json)

Report the crossed comparison so readers can distinguish adding constraints from changing the acquisition order. A practical claim of more reliable or earlier decisions needs prespecified multiple dates, including fields that violate the caps, with interval misses, infeasibility and abstention counted. The reported one-date contraction and the held-day product falsification are supported.

### R2-M3 | Reference stability and source independence are distinct requirements

**Severity Major · Blocking No · Axis Evidence validity**

**Claim pointer** Summary, the 49-reading result and Figure 6. **Evidence pointer** All four fully revealed platform signs fail the archive’s double-month stability rule. The extra exclusion of zero comes from H03, whose entire support is 18 days in one occupied block. Product assimilation or calibration exclusion is unverified for the platforms. The GDAC audit adds vertical structure from a convenience sample, with eight summer profiles on one float, no eligible winter pair and unresolved product use. [Reference signs](../../equal_observation_budget/results/reference.csv) · [Archive matching and provenance](../../equal_observation_budget/README.md#L14-L28) · [Profile audit](../results/argo_profile_audit.csv)

Name both requirements in the Summary. A shelf forecast claim requires independent, time-, depth- and footprint-matched observations across platforms and seasons, plus a stable signed contrast on that support. A mechanism claim additionally needs matched evidence on the relevant terms of the heat budget. Both expanded claims remain unsupported. The reported width and negative diagnostic results stand.

## Minor comments

None identified beyond the revisions above.

## Recommendation posture

Correct the proxy comparison and the reference wording. The bounded study makes a credible methodological case. Field-campaign performance and the causal shelf mechanism remain open.
