# Equal-cost observing design

The inherited 65.83% shifted coverage came from a directional layout fitted under one law. The Phase 7 follow-up is a new shelf-shaped simulation. It does not reuse the old observation-cost units or imply real ocean performance.

## Frozen design

Eight sites are 45 km apart. Each site can be unoccupied, surface (one cost unit), or subsurface (two units), with an observation per modeled seasonal state when occupied. Signed contrast weights change near the synthetic front. The nominal and persistent correlated-shift covariance laws and common-sensor bias cap were specified in code before evaluating the stress draws. Comparison is exact-cost at 2, 4, 6, 8 and 10 units. The comparators are a seeded random layout, nearest-site uniform coverage, lowest nominal field variance, lowest nominal contrast variance, robust layout and a front/trough state rule. The random comparator uses one fixed draw per budget.

For each layout the code computes a nominal linear gain and a two-law minimax variance gain. For the latter, let \(v_k(g)=E[(q^\top T-g^\top Y)^2]\) under centered law \(k\). Each quadratic has positive definite Hessian because the observation noise includes positive independent variance. The maximum of the quadratics is coercive and convex. In its epigraph formulation, any feasible gain and strictly larger epigraph value satisfy Slater's condition. The dual is the maximum over a mixture weight \(0\le\lambda\le1\) of the minimum of \(\lambda v_0+(1-\lambda)v_1\). The gain at that mixture solves the corresponding positive-definite linear normal equation. The optimum equalizes active law variances at an interior weight, or the boundary law is already worst at its own optimum. Reported maximum computed primal–dual gap across the enumerated layouts is below \(1.8\times10^{-8}\).

The final robust criterion minimizes the exact moment cutoff **among every enumerated layout and those two candidate gains**. A common offset of magnitude ≤0.22 contributes at most \(0.22|\sum_i g_i|\) to the bias; the variance cap is the maximum over the two declared laws. This is exhaustive over the specified finite class, not globally optimal over all biased nonlinear estimators or with arbitrary ocean dynamics. The half-log reduction in nominal variance is a Gaussian information measure only for the corresponding Gaussian inference model and otherwise a design diagnostic.

## Operating characteristics

At six units, 784 layouts were enumerated. Under the correlated shift, the nominal directional rule shows 81.95% coverage, width 0.286 °C², 82.40% correct declarations and 17.20% abstention. The moment-robust rule shows 100% sample coverage, width 0.933 °C², 47.23% correct declarations and 52.77% abstention. These are realized-sign decisions over 6,000 independent simulated fields, distinct from power against a fixed scalar effect. Uniform and field optimal happen to select the same layout at six units.

Under the heavy-tailed, variance-preserving t4 stress, robust coverage is 99.67%. Under the MNAR zero-fill stress, it drops to 78.23%, with 3.13% wrong declarations. The censor is conditional on unobserved temperature, and zero filling changes the mean. Neither the trained gain nor the bias cap certifies this pipeline. A real operator would need physical completion bounds or would abstain on unresolved footprints. The wider robust intervals and loss of correct declarations rule out a blanket efficiency claim. No minimum real-world deployment cost can be deduced.

[Layouts](results/network_layouts.csv) · [Exhaustive search results](results/network_search.csv) · [All stress laws and outcomes](results/network_operating.csv) · [Code](scripts/network.py)
