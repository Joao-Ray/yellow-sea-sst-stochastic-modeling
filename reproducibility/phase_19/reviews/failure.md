# Internal simulated mathematical review of the failure certificate

I checked the tie at θ = 0.1, b = 0.2 and ρ = 0.005 in `scripts/failure.py`. The failure claim survives the following attempts to reverse its inequalities.

**F1. Competing declarations.** At this tie either sign is wrong. Continuing potential sequences after a first hit leaves the union event unchanged. Given the common factor, the true positive and negative hit events are increasing and decreasing respectively in the same independent readings. Their indicators have nonpositive covariance by product association. They need not be independent. Thus the sum less the product is a lower bound, increasing in both marginal probabilities.

**F2. Integration between factor centres.** Use the fixed event in the original readings, since in centred noise coordinates the boundary itself would move. At symmetric displacements ±u the joint density of factor and readings averages to the central density times exp(−(1+27/199)u²/2) times a hyperbolic cosine. Dropping the cosine and integrating the quadratic lower bound over |u| ≤ 1/4 gives the factor 1−(1+27/199)/96. The omitted tails outside ±5 have nonnegative mass. This check does not require monotonic risk in correlation.

**F3. Terminal rounding.** Both barriers round upward. Discarding escapes below −6 and rounding increments down can lose true hits only. Conditional variance of 400 times a score increment is 79600. The terminal band has 240 live grid sites. I independently propagated surviving masses forward by FFT in `tests/audit_failure.py`. Every one of the 40 floating single-hit values exceeds its directed lower mass. After the same factor correction I obtain 0.05235867077 before integer deductions. This is a diagnostic. The directed lower bound above 0.052358 comes from `results/failure.txt`.

The certificate refutes the old rule under this specified law. It does not establish that the tested physical instruments have this correlation, or that alternative policies fail.
