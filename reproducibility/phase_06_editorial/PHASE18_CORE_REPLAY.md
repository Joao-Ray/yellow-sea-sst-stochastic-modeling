# Phase 18 | Independent checkout replay and limits
19 December 2026 UTC. Source: [Phase 18 pinned commit](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/commit/59e4d2ac2c6743a2206b644433828b655bd7ef02). No manuscript, certificate or protocol was changed.

## What was rerun

In a fresh export on a separate cloud environment, all 127 entries in the Phase 18 SHA256SUMS passed. Python 3.12.16 and NumPy 2.3.5 were used; this does not reproduce the producer's exact dependency lock. Assertions were enabled. The released PDFs were checked as a four-page note and a seven-page supplement, not a replacement for the integrated manuscript.

- `python lower.py` printed `0.04634 24.484468418454334` and `0.00366 24.508031198979673`, matching the checked-in log. The advertised lower endpoint 24.48 is conservative.
- `OPENBLAS_NUM_THREADS=1 python upper.py` exited successfully and printed `(149409637, 40, 0) 147247087 168752685865 28.125447644166666 1.1489153449414489`, matching the checked-in log. The cost ratio is less than 1.149 for the stated experiment, below the 1.15 target. The nominal wrong-call bound is about 4.9803%, just 0.0197 percentage points below 5%.
- This checks the released core computations on a separate environment, not the proof reduction, every dependency, all auxiliary scripts, or independent scientific verification. In particular it is not a new end-to-end rerun of run.sh.

## The sensitivity result is larger than simulation noise

From the [released stress counts](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/59e4d2ac2c6743a2206b644433828b655bd7ef02/reproducibility/phase_18/stress.csv), I independently computed pointwise 95% Wilson Monte Carlo intervals. Each row has 400,000 simulated tie paths; the intervals describe binomial simulation variability for each fixed scenario, not uncertainty about ocean parameters. Common random seeds pair scenarios, so these rows are not independent comparisons.

| Phase 18 tie simulation | Wrong decisions | Rate | 95% MC interval |
|---|---:|---:|---:|
| Nominal, rho=0 and intercept SD=0.5 | 19,519 | 4.880% | 4.813–4.947% |
| Common component 0.5% of pair-difference variance, intercept SD=0.5 | 21,783 | 5.446% | 5.376–5.517% |
| No common component, intercept SD=0.6 | 21,927 | 5.482% | 5.412–5.553% |

The perturbed rows do not refute the nominal certificate. They do rule out treating the nominal 5% guarantee as robust to the particular perturbations tested. The six retrospective pair contrasts reuse stations and measure differences in seawater temperatures, not matched forecast errors or the size of the shared instrument component.

## Editorial recommendation

Keep the cost bound and the dependence stress plot together in any integrated draft. Specify the exact Gaussian law and distinguish *worst expected cost on separated states* from the 70.5 maximum bill. Keep historical pairs as context, not observational confirmation. The next review should check the post-review proof sections S6–S8 and the model-to-field interpretation before altering the journal recommendation; the external 2027 design and the separate NOAA/RSS staging workflow are unchanged.
