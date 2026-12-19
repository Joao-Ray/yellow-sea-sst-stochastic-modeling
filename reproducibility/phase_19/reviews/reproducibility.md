# Internal simulated review of reproducibility

The reviewer contributed the spectral sections and examined the separate switch proof, certificate and simulation code before final assembly. This is an internal cross-check. No independent human review or blind review of a final typeset article is implied.

The switch is useful to researchers who need a defensible fallback after detecting dependence. The central simplification is that a single joint pair avoids exposing the score to repeated correlated differences. The bridge calculation is standard. A clear explanation of independence between channels is essential for ocean readers.

## Major concerns

**REP-1. Blocking for a clean reproduction claim.** At review time, running `python scripts/certificate.py` in the base interpreter failed with a missing `flint` module. Supplying python-flint 0.9.0 reproduced `results/certificate.txt` byte for byte. Pin the distribution name and test the command in a separate environment before claiming a complete rerun.

**REP-2. Blocking for a global simulation claim.** In `experiments/paths.py`, the separated switch example uses b and e both zero. The analytic proof in `theory/robust_sequential_identification.tex` separately bounds worst starting mean and worst drift. Treat the simulation as a point check. It does not estimate worst power, and one simulated common switch row across noise laws is justified only by the specified independence of the untouched channels.

## Minor comments

**REP-3.** The assertions in `scripts/certificate.py` originally required power above .95 and cost below 35.93. Tighten them to the actual manuscript endpoints .95713 and 35.926. Disable optimized execution that drops assertions.

## Independent arithmetic

I computed variance as (48/35)^2 times 7/12 plus 1/2, reconstructed the eight vertex bounds with exponent minus twice the drift divided by .32 and integrated the conditional passage bound directly against the Gaussian starting density by adaptive quadrature. Binary64 results were .04985530036476943, .9571345508036727 and 35.92590282265387 for error upper bound, power lower bound and price upper bound. These confirm displayed precision only. The directed guarantee comes from the real-ball arithmetic and proof. The final package and remote copy were outside this review.
