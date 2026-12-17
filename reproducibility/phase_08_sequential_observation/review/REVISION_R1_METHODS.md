# Reviewer 1 | Revision round

## Overall assessment

The bounded case is established. The conditional decision guarantee, the optimal-recovery modulus, and the four-versus-six finite witness support the distinction between acquiring more data and acquiring information that resolves a ranking. The aggregate archive supports 49 real reveals, mean widths of 10.705, 10.351 and 6.662 °C², and zero reference directions meeting the frozen rule. The native-grid counts also reconcile. The held shelf fields violate the cap on 2,112 of 873,545 edge-days and on 383 of 731 dates. My archive assessment covers the released aggregates and reference diagnostics. I did not reconstruct the complete source archive. [Archive curves](../../equal_observation_budget/results/budget_curves.csv#L7) · [Reference diagnostics](../../equal_observation_budget/results/reference.csv#L2) · [Native-grid counts](../results/physical_feasibility.csv#L8) · [Exact design](../results/exact_design.json)

## Assessment against the five criteria

- **Originality** The frozen forecast-score formulation, switching witness and observed comparison of marginal and simultaneous constraint failures are the contributions visible here. The concentration and decision-tree arguments are established methods.
- **Scientific importance** The empirical distinction between a narrower interval and an independently established rank matters for regional verification. The revision leaves the size and prevalence of the resulting decision problem outside the tested settings open.
- **Interdisciplinary readership** Forecast evaluators, remote-sensing researchers and observation-network designers can use the score projection to identify where shared errors and sensor placement matter.
- **Technical soundness** The central proofs and headline arithmetic withstand the stated checks. The empirical comparisons of strategies combine acquisition rules with different assumptions about the field and sensors.
- **Readability for nonspecialists** The shared-error and switching examples explain the problem concretely. The reader still has to infer which gains come from the observations and which come from the assumptions. [Manuscript](../MANUSCRIPT.md) · [Figure captions](../../phase_08a_nature_figure/CAPTIONS.md)

## Major Concerns

### R1-M1 | The proxy comparison conflates acquisition and admissible-set changes

**Blocking No.** The reported widths are valid descriptions of two workflows on the selected product date. Estimating the gain from directing sensor placement with the graph requires holding the admissible set fixed.

The box and graph widths already differ at zero reveals, 28.584 versus 19.561 °C². Using the deposited acquisition orders, exact archived reveals and the published constraints, I obtained widths of 22.895 and 5.775 °C² for the same loss-leverage prefix under box and graph constraints, respectively. For the same physical-directional prefix, the corresponding widths are 24.091 and 3.430 °C². The large difference between the reported workflows therefore includes a substantial change to the assumed feasible set. The smaller comparison within the graph remains conditional on the selected date, which violates zero registered edges. Report both acquisition orders under both sets if claiming a placement advantage, and show the zero-reveal widths alongside the comparison. **Claim pointer** Results, 49-reading section and Fig. 3d. **Evidence pointer** [Widths](../results/proxy_budget_paths.csv#L72) · [Acquisition orders](../results/proxy_acquisitions.csv) · [Constraint and selection code](../scripts/shelf_analysis.py#L167) · [Date closure](../results/proxy_case.json#L5)

### R1-M2 | The nominal simulation fits different policies by construction

**Blocking No.** The rates describe the specified joint policies on a common tape. An inference about coupling or acquisition on its own requires a matched comparison.

The nominal generator draws shared offsets from {−0.4, 0, 0.4}. The coupled rule admits all three, while the directional comparator admits only zero. On nonzero-offset tapes its observation model omits the true means. The reported 0% and 1.4% wrong-decision rates therefore compare a rule operating within its specified nuisance support with a comparator exposed to nuisance misspecification on part of the same nominal law. The coupled rule also makes fewer correct declarations, 47.4% versus 62.8%. Show a common offset model when varying acquisition, and a common acquisition rule when varying model support. A zero-offset stratum would help readers interpret the existing comparison. Lower-budget points are snapshots of trajectories planned with a cost-36 ceiling, which should be explicit if the curves are used to discuss smaller campaign budgets. **Claim pointer** Results, equal budget and risk, Methods and Fig. 5. **Evidence pointer** [Policy and generator code](../scripts/stress.py#L32) · [Directional results](../results/stochastic_operating.csv#L118) · [Coupled results](../results/stochastic_operating.csv#L166)

## Minor Comments

**R1-m1 | Conditions for extrema and the difference set.** Proposition 1 allows a nonclosed admissible set, so minima and maxima need not exist. Use infimum and supremum, or assume compactness for the stated extrema. Proposition 2 gives the correct general formula in terms of E−E. Its simplification E−E = 2E holds for convex origin-symmetric sets. For the symmetric compact set E = {−1, 1}, the difference set is {−2, 0, 2}, while 2E is {−2, 2}. State the convexity condition explicitly. **Evidence pointer** [Proposition 1](../THEORY.md#L7) · [Proposition 2](../THEORY.md#L17)

## Recommendation posture

Revise the comparison language and the two scope conditions. I found no issue fatal to the stated bounded conclusion. A validated shelf ranking, field error guarantee or general acquisition advantage would require evidence beyond this packet.
