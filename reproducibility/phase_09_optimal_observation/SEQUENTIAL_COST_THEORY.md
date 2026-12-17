# Conditional information and the cost of ranking

Fix two forecast arrays a and b and normalized weights w. For squared loss, D(T)=Σw(a−b)(a+b−2T). Write x=(T,bias,physics), with action means H_i x. Consider a finite catalog of single-use measurements Y=Hx+ε, ε Gaussian with known common positive-definite covariance Σ. The ordering and stopping decisions may use previous observations and independent randomization. Costs k_i are strictly positive. The target is the sign of D.

## Two-state lower bound

Choose fixed states x₊ and x₋ with opposite signs and let δ=H(x₊−x₋). After observing S, the conditional KL for observing i is
I(i|S)=(δ_i−Σ_iS Σ_SS⁻¹δ_S)²/[2(Σ_ii−Σ_iS Σ_SS⁻¹Σ_Si)].
If correct positive declarations under x₊ have probability at least p and erroneous positive declarations under x₋ have probability at most α, with p>α, then
E₊[cost] ≥ kl(p,α) / max_{i,S} [I(i|S)/k_i].
When the denominator is zero the two requirements are incompatible.

Proof. Under each state, conditional Gaussian regression gives the same innovation variance and the displayed difference in conditional means. Along a transcript the action, stop, and declaration kernels agree between states, so only measurement likelihoods contribute. The chain rule on the finite horizon, padding after stopping with deterministic symbols, gives expected log likelihood ratio E₊Σ_observed I(i|S). Projecting the transcript onto the positive declaration event gives binary KL by the log-sum inequality. Binary KL increases in its first probability and decreases in its second probability when the first exceeds the second. Bound each conditional information term by its price times the maximum ratio. This proves the claim. The negative declaration gives the converse bound with states reversed. Taking the supremum over opposite states yields a potentially stronger bound for a composite problem.

## Achievable bound for a fixed subset and two simple states

A subset S with information J=δ_SᵀΣ_SS⁻¹δ_S/2 has log likelihood ratio distributed as N(±J,2J). The sign rule at zero has per-state error Φ(−√(J/2)), with no abstention. Thus the least cost among subsets with J≥2[Φ⁻¹(1−α)]² is a finite upper bound when such subsets exist. This construction uses known simple hypotheses and cannot be transferred to a composite unknown-bias problem without a test that addresses the nuisance.

## Complementarity and impossibility

Let one measurement have location mean difference d and the other measure only a shared bias with mean difference zero. Set unit noise variances and correlation r. Seeing the calibration measurement alone gives zero information. Seeing it after the sensitive measurement adds d²r²/[2(1−r²)] for 0<|r|<1. Information is therefore not generally submodular. Conversely, if H(x₊−x₋)=0, even the full transcript cannot distinguish the states. A common offset confounded with temperature can produce this situation when no calibration action exists. These examples require no assumptions about missingness. Informative availability requires a joint model for its conditional law and can itself carry information.

The proof applies classical stopped-experiment change of measure and Gaussian conditioning. The practical contribution is an explicit diagnostic for correlated calibration actions in this SST ranking problem. General novelty and optimality remain unestablished. Compare Kaufmann, Cappé and Garivier (2016), https://jmlr.csail.mit.edu/papers/v17/kaufman16a.html and Garivier and Kaufmann (2016), https://proceedings.mlr.press/v49/garivier16a.html.
