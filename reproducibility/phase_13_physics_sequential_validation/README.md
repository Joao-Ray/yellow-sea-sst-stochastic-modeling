# Phase 13 | Physics-constrained sequential identifiability and independent ocean validation

[Article](paper.pdf) · [Proofs](math.pdf) · [Frozen plan](PROTOCOL.md) · [Data audit](OBSERVATIONS.md) · [Prior work](LITERATURE.md)

Status: conditional theory and retrospective analysis. External validation pending. The 2027 window is future work, with no scheduled monitoring. The independent internal role reviews are simulations. See REVIEW_math.md (including proof audit), REVIEW_ocean.md, REVIEW_stats.md and REVIEW_editor.md. No journal endorsement or priority claim.

## Reproduce

Run `bash run.sh` inside this folder using Python 3.12 with requirements.txt and pdfLaTeX. Source CSVs are included. In a checkout analysis.py regenerates section.csv from the inherited NPZ after hashing. Standalone it reads the supplied extract. Set SHELF to override the NPZ path. Logically compare numbers to 1e-7. LP ties and regenerated binary metadata may vary. Checksums apply to the released snapshot. Run from a copy to preserve it.

For visual checks we fetched the Python alignment and rendered collision tools and workflow references from [Nature Skills](https://github.com/Yuan1z0825/nature-skills/tree/53cecc0d65c9a0113bd34e00e1e0567c8c38f60e/skills), using the repository pin. Set NATURE_SCRIPTS to its nature-figure/scripts folder for these optional QA checks. Source files remain upstream.

## Lineage

The parent is 0450c742b9a64914e45db5b0780ec808c3a8ba51. Phase 12 had the same tip as 11. We used the [Phase 1–5 integrated audit](../phase_06_scientific_breakthrough/PHASE_01_05_INTEGRATED_AUDIT.md) for temporal leakage, linear estimability, incompatible budgets, matching and archive scope. Phase 6/6A and 7 motivate the independence and support gates. Phase 8 provides separate instrument and product targets and the edge failure test. Phase 9–10A supplied the optimal observation context, sparse and mobile controls and source fields. Phase 11 distinguishes expected cost from power at a hard cap. Prior runs were not all regenerated.

## Source inventory and figure map

|File|Origin and units|Use|
|---|---|---|
|platform_support.csv|equal_observation_budget/results, historical counts, km and minutes|F1|
|section.csv|phase_10a_figure_reconstruction/source_data/glorys_shelf_2024.npz, °C, m, °C/km and degrees|F1, F4|
|exchange.csv, threshold.csv|math.tex and analysis.py, figures.py, dimensionless r and °C|F2, F3|
|frontier.csv, sensitivity.csv|decision.py finite probability model, scenario prices, proportions|F5|
|physical_feasibility.csv|phase_08_sequential_observation/results, regional archive counts and °C|F6|
|ocean_daily.csv, movement.csv|phase_10_integrated_manuscript/results then analysis.py, °C²|F6|
|candidates.csv|linked public catalogues, metadata only|external audit|

Inherited paths are relative to reproducibility/. Upstream dataset terms continue to apply. No new restricted raw data or original forecast caches are released. See the parent source manifests for archive provenance. Movement ranges are sensitivity diagnostics. Exact calculations have no sample error bars. The added gradient, delete-strip analysis and threshold grids are exploratory. The LP grid was refined after the coarse grid failed above 10% power. LinearC and error-cap sensitivity were added during review. These additions do not modify the locked primary threshold.
