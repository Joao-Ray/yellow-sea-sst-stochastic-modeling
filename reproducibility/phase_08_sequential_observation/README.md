# Phase 8 · Sequential observation and forecast identifiability

[English manuscript](MANUSCRIPT.pdf) · [Proof supplement](MATHEMATICAL_SUPPLEMENT.pdf) · [中文总结](SUMMARY_ZH.md) · [Science and limits](SCIENTIFIC_PROGRESS_REPORT.md)

[Claims and evidence](CLAIM_EVIDENCE_MATRIX.csv) · [Issue tracker](FATAL_ISSUES_TRACKER.csv) · [Independent observations](INDEPENDENT_OBSERVATION_REPORT.md) · [Physics](PHYSICAL_MECHANISM_REPORT.md) · [Nature Skills usage](NATURE_SKILLS_USAGE.md) · [Reviews](NATURE_REVIEW_REPORT.md) · [Author responses](RESPONSE_TO_REVIEWERS.md)

[Art and methods](../phase_08a_nature_figure/) · [Extended Data atlas](../phase_08a_nature_figure/EXTENDED_DATA_ATLAS.pdf) · [Before/after plates](../phase_08a_nature_figure/FIGURE_BEFORE_AFTER.pdf)

The historical manuscript, registered in situ archive, and Phase 7 verification are incorporated through the actual Git ancestry. Initial and ancillary protocols remain frozen. Post-review comparisons are documented separately. The public NOAA/Argo archives used in the new calculations are served with hashes and exact provenance. The original record-level iQuam and forecast archive needs the frozen historical bytes. The [later Korean anchor screen](../phase_06_editorial/ANCHOR_SCREEN_KOREA.md) is indexed as a candidate-source update.

## Recreate the outputs

From a full checkout with the [locked Python runtime and full skills](../phase_08_nature_skills/README.md), use:

~~~bash
D=reproducibility/phase_08_sequential_observation
F=reproducibility/phase_08a_nature_figure
P=.nature-runtime/venv/bin/python
"$P" "$D/scripts/theory.py"
"$P" "$D/scripts/shelf_analysis.py"
"$P" "$D/scripts/stress.py"
"$P" "$D/scripts/stress.py" --common-state
"$P" "$D/scripts/crossed_proxy.py"
mkdir -p .nature-runtime/phase8/rss
"$P" "$D/scripts/prior_date_proxy.py" .nature-runtime/phase8/rss/AMSR2_20240715.nc
"$P" "$D/scripts/observation_checks.py" --argo-cache "$D/source_data/argo" --probe-cache .nature-runtime/phase8/probes
MPLCONFIGDIR="$PWD/.nature-runtime/phase8/mpl" "$P" "$F/scripts/plates.py" --font-dir /path/to/Arial
MPLCONFIGDIR="$PWD/.nature-runtime/phase8/mpl" "$P" "$F/scripts/companion.py" --font-dir /path/to/Arial
"$P" "$F/scripts/figure_audit.py" .nature-runtime/phase8/proof
"$P" "$D/scripts/build_pdfs.py" --scratch .nature-runtime/phase8/pdf
"$P" "$D/scripts/verify_phase8.py"
~~~

Provider network responses can change. The five SHA-verified native NOAA files and 24 verified Argo records already committed here are sufficient for the main native-field and profile results. The RSS cutoff sensitivity can be checked against the deposited 651-cell scenario table and its original scene hash. The historical stage remains subject to the Phase 3 operational freeze.
