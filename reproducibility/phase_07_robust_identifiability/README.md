# Phase 7 · Robust identifiability under shifting observations

[English paper](MANUSCRIPT.pdf) · [Proof supplement](SUPPLEMENT.pdf) · [中文总结](SUMMARY_ZH.md) · [Evidence plates](figures/) · [Frozen protocol](configs/PROTOCOL.json)

[Integrated audit](PHASE_06_07_INTEGRATED_AUDIT.md) · [Claim–evidence links](CLAIM_EVIDENCE_MATRIX.csv) · [Issue tracker](FATAL_ISSUES_TRACKER.csv) · [Four-perspective review](NATURE_REVIEW_REPORT.md) · [Figure audit](FIGURE_BEFORE_AFTER_REPORT.md) · [Source data](source_data/README.md)

Run from this directory in Python 3.11 or 3.12 with Arial and Pandoc/XeLaTeX for production files.

~~~bash
python -m pip install -r requirements.txt
(cd configs && sha256sum -c PROTOCOL.sha256)
python scripts/check_theory.py
python scripts/regions.py source_data/noaa_oisst_ncss
python scripts/network.py
python scripts/statistical_validation.py
python scripts/figures.py --font-dir /path/to/Arial
python scripts/build_pdfs.py --scratch /path/to/scratch
python scripts/check_release.py
~~~

Official acquisition and salinity scripts retain source hashes and URLs. The signed [staging](PROSPECTIVE_READINESS.md) record is verifiable without running an issuance schedule. Repeating the model rehearsal uses the Phase 3 pinned source, NOAA state files, NumPy 2.1.3 and scikit-learn 1.7.2.
