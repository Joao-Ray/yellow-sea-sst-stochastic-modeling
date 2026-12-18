# Phase 16 | What the locked 2027 field gate can resolve

18 December 2026. **Design arithmetic only.** No labels accessed, no forecasting or field results generated, and no change to the original lock.

## 12 is an optimistic denominator, not a sample-size promise

The [locked field protocol](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/1b4cb2a58ff1551e9e189d331a56c22a48f63016/reproducibility/phase_16/PROTOCOL.md) allows one complete calendar year, non-overlapping 30-day windows starting 1 January, at least 20 eligible dates per window, and class-specific evaluation. That is at most `floor(365/30) = 12` complete windows per area, before missingness, unresolved reference classes or finer denominators for declared directions. Platform-days and collocations improve the within-window reference; they do not supply extra independent decision windows.

As a best-case precision illustration, assume independent, identically distributed Bernoulli windows within the class of interest. For zero wrong in n, the one-sided exact 95% upper bound is `1 − 0.05^(1/n)`; for all n correct, the corresponding lower bound is `0.05^(1/n)`. These follow by inverting the binomial probabilities of the two extreme outcomes. They are **not** confidence bounds from observed data and do not assume that non-overlap makes ocean windows independent.

| Hypothetical denominator | Upper wrong rate if zero wrong | Lower correct rate if all correct |
| --- | ---: | ---: |
| 12 (one area, all windows in one denominator) | 22.09% | 77.91% |
| 48 (all four areas hypothetically pooled) | 6.05% | 93.95% |

The pooled row is an arithmetic comparison only, not a permissible replacement for the locked region- or class-specific evaluation. Even under these ideal assumptions, the separate one-sided targets need at least 59 independent zero-error cases in an applicable wrong-rate denominator and 14 independent all-correct cases in an applicable correct-rate denominator. These are optimistic minima, not power calculations; clustering, errors, incomplete classes and simultaneous confidence can require far more.

## Reporting decision

Preserve the current 2027 lock, stopping date, reference error propagation, area, classes and point criteria. A field run can pass a descriptive point-rate target without certifying a population rate. Report region-by-class numerators and denominators (including unresolved references, declarations, wrong decisions and abstentions) and distinguish failed eligibility, missing classes, or merely imprecise rates. Treat the year as a prospective pilot for estimation and feasibility, not certification of 5% risk or 80% correctness. If certification is needed, freeze a separate powered design on independent external data with explicit class denominators, dependence handling and multiplicity, rather than extending, pooling or relabeling this lock after outcomes.

[Phase 16 illustrated manuscript](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/1b4cb2a58ff1551e9e189d331a56c22a48f63016/reproducibility/phase_16/MANUSCRIPT.pdf) · [Phase 17 separate proof note](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/7cf8735a47674bb3542afb3507199ccdf8ed1998/reproducibility/phase_17/PAPER.pdf). The latter deals with information under assumed Gaussian error mechanisms; its [historical California diagnostic](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/7cf8735a47674bb3542afb3507199ccdf8ed1998/reproducibility/phase_17/README.md) does not meet the locked field criteria or validate ocean sampling switches. Neither item alters these denominators. The separate NOAA/RSS product-only workflow is not part of this audit.
