# Internal simulated review for Annals of Statistics

I examined the switch and spectral proofs and the envelope code independently of their authors. I contributed the benchmark audit and the conditional loss argument, so this report cannot serve as external validation of those sections. The material reviewed preceded final manuscript assembly. No priority claim follows from this exercise.

## Major concerns

**A1. Scope of minimax claims. Blocking for a claim of a positive robustness premium.** In `results/envelope.csv`, even the largest lower endpoint lies below the independent upper endpoint. All intervals admit an unchanged optimum. The larger upper price accompanies a different policy. For a nested class including independence, report the premium interval starting at zero. For known nonzero correlation, set inclusion no longer justifies that sign. The ratio column bounds within-model suboptimality only.

**A2. Stopping and temporal dependence. Blocking if the innovation proof is absent.** In `scripts/envelope.py` the expression at random purchase count cannot be justified by conditioning a fixed-length Gaussian likelihood on that count. Selection changes its law. Conditional on the shifted intercept, the next joint difference has conditional precision increment
(1−ρ)/[(1+(n−1)ρ)(1+nρ)] after n previous purchases. The same-history KL chain rule charges this deterministic increment before seeing the draw. It decreases, justifying the first local maximum search. State the potential sequence advances in purchase order. A calendar-time AR model with intervening gaps or a channel choice among multiple independent records can invalidate this expression. The audit in `tests/audit_crosscheck.py` independently summed these increments for 101 draws and recovered all peak indices and all downward roundings. This floating check supplements the directed proof.

**A3. Limits of covariance robustness. Blocking for arbitrary cross-action dependence.** In `theory/robust_sequential_identification.tex`, setting the first difference noise equal to a standardized initial ordinary residual preserves each marginal but changes initial score variance. This defeats the stated moment calculation if independence is dropped. The explicit independent streams assumption excludes this attack. Retain it in the abstract and distinguish the fallback. I checked the second derivative in the tie parameter and attempted interior violations on a feasible grid. The largest exponential envelope was 0.04985530 at (0.1, 0.2, −0.1). The vertex argument, rather than grid resolution, supplies validity.

## Minor comments

**A4. Spectral endpoint.** In `theory/finite_horizon_identifiability.tex` the strict endpoint relies on positive definiteness of all longer prefixes. A process repeating n independent white draws periodically has identity covariance at length n and zero-frequency mass 1/n. Its next block is singular. This attempted counterexample supports retaining that hypothesis. Replicating the same finite block identifies its population law but leaves the extension unresolved.

**A5. Rates.** In `theory/information_saturation.tex` both replication counts must be at least of logarithmic order, and sufficiently large logarithmic multiples suffice. A much larger count also succeeds. Do not state that both must have exactly logarithmic order.

**Recommendation.** Major revision before a statistics submission. The finite-risk construction is checkable, but a general optimal-cost theorem or matching dependence-sensitive rates would materially improve the case. The sharp atom interval uses classical moment theory. Separate that contribution from the applied decision problem.
