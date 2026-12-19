# Reproduction notes
Work on a disposable full clone of research/phase-22-physical-sequential-limits. The Phase 22 build writes only its own derived files. Verify the signed-off snapshot first from repository root with

    sha256sum -c reproducibility/phase_22_unified_audit/SHA256SUMS

The manifest covers every tracked file in both Phase 22 directories except itself. DATA_PROVENANCE_MATRIX covers all parent files separately. Do not run the inventory against changing refs for a byte comparison. The initial branch list predates the new head.

Use Python 3.12, requirements.txt, Pandoc, XeLaTeX, DejaVu Serif and Liberation Sans. Run the repo's pinned skill installer at repository root, then

    python reproducibility/phase_08_nature_skills/scripts/install_skills.py
    cd reproducibility/phase_22_physical_sequential_limits
    bash reproduce.sh

The build uses archived regional NetCDF, float and design-unit tables from phases 19 and 21. No new downloads of observations. Historical tests and archive indices are separate. search.py is an optional live metadata refresh and changes the search snapshot. Pinned Nature Skills upstream 53cecc0d65c9a0113bd34e00e1e0567c8c38f60e. See qa.txt for Python preflight and PDF text/collision tests. Static warning concerns optional TIFF, the requested PNG, SVG and PDF were exported. No multi-panel alignment gate needed. The three final figure previews were inspected. PDF QA does not establish journal acceptance.

The second run used an isolated copy. Numeric tables and all nine figure files matched bytewise. Manuscript.pdf bytes varied but all four pages had identical PyMuPDF text and default-scale rendered samples. Python dependencies were supplied through a local target plus the base environment, not a clean-room lockfile installation. The first bounds/stress build used NumPy 2.3.5 and pandas 2.2.3, replay used the versions in requirements.txt. Do not rely on bytewise manuscript rebuilds. Decimal grid values and Monte Carlo SEs are approximations, directed.txt gives separate enclosures.

## Trace
d9058b2 inventory and archive logs, 0eaaa44 theory, 13878c1 computations and protocols, e9fa6b0 article and search, 2b087a7 directed checks, extra historical tests, figures, simulated reviews and responses. Review files report the pre-revision draft. After review we added the latent model, root formula, explicit threshold, area weights, three-date cancellation control, raw profile checks and covariance corrections. Field calibration, full literature verification and historical line-by-line proof review remain open.
