# Supplementary information

## 1. A conditional two-state risk bound for forced rankings

Let the forecast pair and the evaluated support be fixed, and let an observed summary $y$ admit a nonempty set $F(y)$ of latent temperatures. The true contrast is $D(T)=c-2\langle g,T\rangle$. A ranking rule can declare $+$, declare $-$, or abstain. Its probabilities at $y$ are $(p_+(y),p_-(y),p_0(y))$, summing to one. A declaration at a true tie counts as premature.

Suppose two admissible states yield exactly the same summary $y$ and have opposite signs. Their respective error risks are $p_-(y)$ and $p_+(y)$. Thus their larger risk is at least $\tfrac{1-p_0(y)}{2}$. A rule forced to declare has minimax error $\tfrac12$ on the two states when allowed to randomize uniformly. A deterministic forced rule errs with probability one in at least one state. If each sign-specific unconditional directional error must be at most $\alpha<\tfrac12$, the rule must abstain with probability at least $1-2\alpha$ at this summary. The same argument applies for two states with identical observation laws after integrating the decision probabilities with respect to their common law. It does not extend from geometric feasibility to stochastic observational coverage without a justified coverage statement for the constraints.

When $F(y)$ is compact and the sharp range of $D$ lies strictly above or below zero, the corresponding direction is uniformly safe conditional on membership in $F(y)$. If the interval contains zero, no strict direction is guaranteed when a true tie is counted as a failure. If $F(y)$ is empty, the assumed constraints conflict. For independently specified disjoint strata, the support function of the Cartesian product is the fixed-mass sum of the stratum support functions. Coupled constraints restrict this product. The weighted sum of stratum intervals then provides an outer bound, which need not be sharp.

### Counterexamples and archived checks

- With one equal-weight coordinate, forecasts $A=1$ and $B=-1$ give $D(T)=4T$. Set both observed products to zero and allow a residual radius of 0.25 °C. Temperatures $T=\pm0.25$ give identical summaries and opposite signs. Even perfect observed-product agreement leaves the direction ambiguous.
- In two equally weighted strata let each feasible scalar contrast lie in $[-1,1]$. If a physical constraint imposes $D_1+D_2=0$, the pooled contrast is exactly zero. Any claim of sharpness for the independent sum would be incorrect.
- At 0.55 times the observed product separation, the Yellow–Bohai winter sample admits both signs. Summer gives $[-0.941,-0.161]$ °C² on the realized support, while the propagated outer interval is $[-2.162,1.157]$ °C². This change distinguishes conditional sample identification from sampling-aware inference. The observed products and hypothetical radii are inputs to a diagnostic, not latent-truth labels. The original held-platform budgets also fail the separate compatibility gate.

This is a two-point decision lower bound applied to the archived feasible sets. It supplies no priority claim. The closer antecedents include Patton (2011) on proxy loss, Buccheri, Renò and Vocalelli (2025) on biased proxies for forecast evaluation, and standard support-function optimization for partial identification. The formula for directional sensor value in the main text is the Gaussian conditioning formula, which assumes a specified covariance and measurement operator. The released network sensitivity illustrates its dependence on those assumptions.

## 2. Observational and statistical scope

The inherited [Phase 6 supplement](../phase_06_scientific_breakthrough/SUPPLEMENT.md), [theoretical framework](../phase_06_scientific_breakthrough/MATHEMATICAL_FRAMEWORK.tex) and [proofs](../phase_06_scientific_breakthrough/THEOREMS_AND_PROOFS.tex) retain their source numbering. The matched Mediterranean estimate comes from the [paired product replay](../phase_06_editorial/REVIEW_R2.md), which preserves within-day product pairing and calendar-block structure. The separately calibrated decision experiment is documented in the [risk review](../phase_06_editorial/REVIEW_R3.md).

The joint platform/year iQuam result combines the operations of comparing observed products, calibrating with surrogate residuals and checking transported feasibility. The triangle inequality supplies a necessary compatibility test, even with no certified independent target. It does not establish product error magnitudes relative to a common latent temperature. Original iQuam platform records remain with their providers. Argo map points are public data that passed position and time flags. They are distinct from the iQuam matches and have unknown product ingestion.

## 3. Verification of the plate calculations

Run `python scripts/check_release.py` from this directory after building. It verifies the displayed sensitivity cases against the inherited lens, counterexamples, comparability gates and product-specific/paired signs. The test checks values and display dimensions. It cannot establish new observations, archive availability at original issue time, uncertainty validity under alternative laws, or completeness of the heat budget.

## Additional references

- Patton, A. J. Volatility forecast comparison using imperfect volatility proxies. *Journal of Econometrics* (2011). [DOI](https://doi.org/10.1016/j.jeconom.2010.03.034)
- Buccheri, G., Renò, R. and Vocalelli, G. Taking advantage of biased proxies for forecast evaluation. *Journal of Econometrics* (2025). [DOI](https://doi.org/10.1016/j.jeconom.2025.106068)
- Tsybakov, A. B. *Introduction to Nonparametric Estimation*, Chapter 2. Springer (2009). [DOI](https://doi.org/10.1007/b13794)
