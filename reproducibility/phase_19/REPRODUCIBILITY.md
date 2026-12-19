# Reproduction record

The remote Phase 18 branch resolved to 59e4d2ac2c6743a2206b644433828b655bd7ef02 before research. A shallow checkout of the branch supplied the prior files. All committed changes are confined to reproducibility/phase_19. The installer at reproducibility/phase_08_nature_skills/scripts/install_skills.py verified 25 complete directories at 53cecc0d65c9a0113bd34e00e1e0567c8c38f60e. The work used the Nature figure, writing, reviewer, citation and data guidance with Python plotting. No prior-release hash or catalogue scan is counted as proof verification.

## Replay scope

A fresh Python virtual environment was created without system site packages. Direct dependencies were installed with pip --no-cache-dir from requirements.txt. The resolved versions are in environment.lock. Runtime was Python 3.12.14 with Linux x86-64 wheels, system TeX Live 2025/dev and Poppler. The scientific run and integrated build were executed in this checkout. This is environment isolation for Python, not a new machine or an external laboratory replication. The [final output log](results/replay.txt) includes the independent forward diagnostic, tracer checks, file summaries and PDF page counts. The script uses fresh plotting caches, a fixed PDF epoch for repeatability and single-threaded BLAS. Build timestamps do not date data collection. PDF object identifiers, platform fonts, Monte Carlo streams across package versions and last floating digits may differ.

The only prior inputs needed by the scripts are the Phase 18 upper.py policy for an exact terminal regression and Phase 16 glorys_shelf_2024.npz for an assimilating model diagnostic. Keep the snapshot of 6990659_prof.nc in ocean_physics. Original instrument files were not redistributed. The calibration audit downloads ten pinned copies and checks them against sources.csv. The portal checks and literature query log document historical retrieval attempts, not a live search in the rebuild.

## Numerical trust boundaries

* The original lower and upper reconstruction uses independent Arb logarithm and Gaussian CDF enclosures, with nonnegative integer mass propagation. The withdrawn 21.2215 calculation is excluded and a path that should reach only the last threshold is checked.
* The failure proof uses a directed backward computation. A separate floating FFT propagates surviving densities forward. It checks directional consistency without supplying the strict bound.
* The switch uses analytic inequalities and 160-bit Arb balls. The purchase-count envelope uses rational differences and 128-bit balls. The fallback uses rational Taylor enclosures. Policy callbacks illustrate execution on floats. Actual quantized readings and pseudo-random generators require implementation validation before operational use.
* The Gaussian sensitivity, deployment planning, Hellinger illustrations, LP cross-check and simulations are numerical diagnostics. No statistical confidence statement is inferred from a hash or from two implementations agreeing.
* Publication sources are manuscript/main.tex and manuscript/supplement.tex. A separate figure bounding-box check plus visual inspection of rasterized pages was used. The build rejects overfull boxes and unresolved citations. The release manifest covers tracked files in this directory other than itself, before rebuilding. It excludes generated TeX intermediates.
