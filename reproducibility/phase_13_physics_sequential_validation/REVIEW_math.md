# Independent simulated mathematical review

Scope: branch benchmark source, finite-state probability calculation, analytical assumptions and priority. This is an internal simulated review. No ocean reference labels enter the check.

## A certificate independent of the LP solver

With four once-only instruments, pre-sample all four independent Bernoulli responses conditional on winner class t and persistent sign b. Any history-dependent rule with a private seed is a randomized map on this larger transcript. Let P_t be its complete bit law after averaging over the fair b once per path. Write r_+(y), r_-(y) for the probabilities of the two declarations given all bits. The minimum of the two powers cannot exceed their arithmetic mean. Bounding each winning density by R P_0 gives

    min(power_+,power_-) <= (power_+ + power_-)/2
                         <= R E_0[r_+ + r_-]/2 <= R alpha/2.

Here R is the maximum over the 16 bit vectors and both winner classes of P_t(y)/P_0(y). It is attained when instruments 0, 1 and 3 agree in the winning direction. The third instrument (index 2) can have either outcome. In the four maximizing cells the masses for the favored, tie and opposed states respectively are 279104, 55275 and 396 per million. Check with exact integer arithmetic in the following standalone Python code.

```python
from itertools import product
from fractions import Fraction
from math import prod
def mass(t, y):
    def numerator(b):
        p = (50+31*t+17*b, 50+31*t-17*b, 50+44*b, 50+39*t)
        return prod(v if k else 100-v for v, k in zip(p, y))
    return Fraction(numerator(-1)+numerator(1), 2*100**4)
R = max(mass(t,y)/mass(0,y) for t in (-1,1)
        for y in product((0,1), repeat=4))
assert R == Fraction(279104,55275)
print(float(R/40))
```

At alpha = 0.05 the upper bound is 0.12623428313. It is attained with three reads. Observe instruments 0, 1 and 3. On unanimity declare the corresponding winner with probability 0.05/(4 × 0.055275), otherwise abstain. The tie spends exactly 0.05, and each winner's wrong-sign probability is 2 × 0.000396 times the same coin probability. Thus 80% power is impossible even with all four readings. This is a likelihood-ratio argument specific to the given model. The achievable ceiling makes no claim of minimum expected cost.

## Interpretation of the numerical frontier

Flow constraints duplicate a selected action's realization weight into each response branch. Nature's probabilities multiply the objective and risks, so this duplication is appropriate. The fixed comparator can randomize its initial order and stop early. The DP comparator implements an extensive-form optimization. Classwise guarantees integrate over the assumed fair sign. They do not hold uniformly in every fixed sensor offset. A terminal declaration is permitted before any purchase. The low-power portion therefore includes randomized declarations without measurements. The greedy variance score is the one-step posterior variance reduction of a discrete label. It does not solve the classical global c-optimal design problem. Report the actual criterion alongside the abbreviation. Numerical equality within LP tolerance does not prove a universal absence of adaptive gain.

## Proof audit of the supplement

- **Observation fibres.** Passed on a finite-dimensional span. Relative interior at zero supplies both signs of every sufficiently short null vector. The Minkowski functional of the compact symmetric body restricted to its span is a norm. The Hahn–Banach extension and factorization through the observation map therefore give a linear rule attaining the lower bound. The class-image argument presumes exact classification of every state, including ties. Abstaining everywhere would trivialize a wrong-sign constraint alone.
- **Sequential radius.** Passed for deterministic policies, an adversarial support body fixed before selection and a pathwise price limit. A fixed schedule copied from the zero transcript is feasible. Both opposed witnesses return precisely that path. An observed-value-dependent feasibility constraint on future actions could invalidate this comparison. The conclusion does not apply to expected loss over private seeds.
- **Vertical exchange.** Passed by independent substitution. With a reference, zero observations force the nuisance into the intersection of its prior interval and the calibration interval. The maximum residual magnitude at zero is min(B,s). When both depths-in-time readings are used, differencing cancels the offset and forces (1−r)|z| ≤ 2e. Choosing the stated late error and the corresponding earlier error reaches this limit or Z, whichever is smaller. The separate witness handles the unbounded mean directly. At r = 1 identical time responses allow no worst-case improvement. For e = 0 and r < 1 the two noiseless times determine z, with a possible discontinuity at r = 1. On the positive-gain segment the derivative is 2Z − 4e/(1−r)². The two switches are conditional on the reference gain lying strictly between zero and the stated maximum.
- **Information budget.** Passed for a bounded horizon, common history-to-action kernel and appropriate conditional laws. Likelihood ratios require domination on sampled paths for finite divergence. In the Gaussian common-shift example, the whole available sequence dominates every stopped partial record from that stream. This argument does not bound a new independent reference channel.
- **Attainment.** A draft cap multiplier 4 failed the claimed exponential tail bound. For x = NJ/A the ratio of the tail exponent to A is (x−1)²/(4x). It equals 9/16 at 4. The sufficient condition is x ≥ 3 + sqrt(8), and the revised source uses multiplier 6. With that correction, the timeout and wrong crossing each use at most half of alpha. The expected-cost proof matches the information lower bound only as alpha decreases to zero for fixed positive signal, noise and prices with enough paired attempts and a growing cap. It gives no exact finite-alpha match for a latent offset process.
- **Routing example.** Passed. Conditional on an unrevealed independent uniform selector, the posterior mean of the winner sign is the observed sign sum divided by M. Majority therefore has the stated average success. A fixed pre-order with early stopping within the cap cannot beat access to its complete prefix. This concerns average success under a specified prior.

**Verdict.** Derivations pass within scope after verification of the corrected timeout cap. Reserve any priority claim pending a wider comparison. The analytic depth-price switching calculation is the clearest contribution. It is conditional on the obligatory late measurement, bounded box errors, persistent identical gain and a known exchange coefficient. A proof that permits uncertain exchange and changing sensor gains would materially strengthen the model.
