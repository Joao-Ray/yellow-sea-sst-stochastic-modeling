# R2b · Internal simulated mathematical review of package prices

Scope is the Phase 15 supplement sections on support, finite-risk price and transitions, plus transitions.py. This reviewer did not derive the package result. This is a targeted second assessment and is separate from the reviewer's contribution to adaptive.md.

## Assessment

The most interesting result for decision theorists and instrument designers is the conversion of an attainable worst-case radius into an exact purchase probability, including the possibility of saturation. The tools of total variation testing and symmetry are classical. The result has a narrow physical interpretation because all random noise lies along a common line after the auxiliary is fixed. I find no blocking defect in the package-specific price formula under its stated assumptions.

## Independent checks

At fixed auxiliary the raw pair is recoverable from the first reading and the auxiliary. Translation of both ocean levels leaves the auxiliary unchanged and realizes an arbitrary score. Compactness gives a pair of shifts separated by 2R even for a disconnected set. Opposite endpoints therefore let the winner and tie means approach to exactly max(0,g−2R) by moving the winner farther if needed. This avoids any interpolation across gaps in the support. The interval overlap yields the stated variation v. Averaging with the reflected decision preserves worst-case feasibility. If b is the no-purchase mass for each sign, the simultaneous inequalities b≥π−q and b≤α+qv−π with b≥0 give both branches of the claimed lower bound.

The proposed b=max(0,π−q) uses feasible probability mass because q≥π−α/2 and π+α/2≤1. The purchased size A=(α−2b)/q lies in [0,1). Indeed if q≥π then α<q. Otherwise α−2b=α−2π+2q<q. The assumed separation of the tie boundaries implies k>L. Thus no interval of length 2L has positive probability in both rejection tails. The probability of crossing the nearer threshold increases linearly from A at the least favourable positive tie to min(1,A+v) at the least favourable separated winner when g≥2R. At v=1 the compulsory purchase mass is π−α/2 and A=0. The two no-purchase sign guesses use all tie error. At v=0 the same-pair obstruction excludes π>α. Equality q=1 needs no guesses.

The restriction on hard-cap equality matters. For DC take Z=0, h=1, ε=0, s=B≥Δ+g, and choose b=−θ and calibration error −b at each of θ=0, ±(Δ+g). Then D=U and C=0 for all three states. The tie limits minimum power to α/2 even with full purchase, achieved by guessing. Substitution into an unrestricted α+v formula would give α.

The active-region derivative and its jump agree with differentiating the support formula. The two-positive extremum uses equal nonnegative increments clipped at t. For a mixed pair cancellation costs at most the rising positive slope since cu≤u. At c=1 the optimizer need not be unique. Full late error is compatible with the increment sum because the early error difference remains between −2ε and 2ε.

## Major concerns

**R2b-M1 · Blocking No for the package result.** The transitions section excludes random mixtures of package types. Separate least-favourable pairs can have different auxiliaries and different ocean parameters for DE and DC. Taking the smaller separate optimum provides an upper bound in a mixed menu. The separate converse does not prove a mixed-menu lower bound. Keep the exclusion beside any headline optimality claim. A common adversarial law or a joint allocation argument would be needed to enlarge that claim.

## Minor comments

**R2b-m1.** In the finite-risk price display specify positive g and the infinite-cost convention for v=0 explicitly. Include the purchased-size check above to make attainability at the kink easier to verify.

**R2b-m2.** In the transitions section a price ratio varying with a hidden parameter would leak information if observable. Treat the oscillatory example as a family of experiments indexed by a publicly known design variable.
