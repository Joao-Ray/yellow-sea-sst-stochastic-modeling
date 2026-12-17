# Phase 10A | Figure reconstruction

The work starts at Phase 10 commit 34cfbb5af255d0cbb60d4066c77bd242594f31f2. The eight figure collections are new exports. Phase 10 inputs, results, manuscript and supplements remain in their original directory.

- [Updated English manuscript PDF](UPDATED_MANUSCRIPT.pdf) and [editable Word manuscript](UPDATED_MANUSCRIPT.docx)
- [Eight-plate atlas](FIGURE_ATLAS.pdf) and [before/after comparison](FIGURE_BEFORE_AFTER.pdf)
- [Figure contracts](FIGURE_CONTRACTS.md), [audit](FIGURE_AUDIT.md), [scorecard](FIGURE_SCORECARD.md), [design references](FIGURE_DESIGN_REFERENCES.md) and [Chinese summary](SUMMARY_ZH.md)
- [Manifest with file hashes](FIGURE_DATA_MANIFEST.csv), [source data](source_data), [figure exports](figures), [scripts](scripts) and [review records](logs)
- [Phase 10 mathematical supplement](../phase_10_integrated_manuscript/MATHEMATICAL_SUPPLEMENT.pdf) and [original experiment protocol](../phase_10_integrated_manuscript/protocol.json)

Run from the repository root using the Phase 8 scientific Python environment or install requirements.txt into a Python 3.12 virtual environment. The supplied figures use Arial. Set FIGURE_FONT_DIR to the directory with locally licensed Arial weights. The rendering script uses Liberation Sans if Arial is unavailable. The study uses the explicit Python preference in the pinned Nature Figure skill (2.8.0, upstream 53cecc0). Dense physical/native grid faces are embedded at 600 dpi to avoid PDF cell seams. Coastlines, arrows, symbols, statistical curves and text are editable. PNGs are 600 dpi in RGB. The plates are designed for 183 mm two-column size.

    export NATURE_FIGURE_SCRIPTS="$PWD/.agents/skills/nature-figure/scripts"
    d=reproducibility/phase_10a_figure_reconstruction
    OPENBLAS_NUM_THREADS=1 python "$d/scripts/replay.py"
    python "$d/scripts/figures.py"
    python "$d/scripts/manifest.py"
    python "$d/scripts/build.py"
    python "$d/scripts/audit.py" /tmp/phase10a_review

The build uses XeLaTeX for the paper and python-docx for the editable Word manuscript. The atlas assembles the eight plates at manuscript dimensions. The Word layout was rendered with the Codex documents skill and LibreOffice. Each figure shares a page with its caption in both formats.

Optional network acquisition is described in the [source-data notes](source_data/README.md). Run acquire.py with a cache path and a dataset name (glorys, hycom or etopo) to refresh native slices and request manifests. Run coast.py with the Natural Earth 1:10m land ZIP to regenerate the coastline crops. Existing source data permit offline redrawing. The original Phase 10 frozen forecast cache is required for full exact regeneration of the original experiments.

The phase diagram and synthetic budget plots address different models. The source-data manifest identifies forecast archives, reanalysis model references and synthetic acquisition models. Independent station observations, closed shelf heat-budget terms, prospective forecast results and independently held-out regional tests remain outside the Phase 10A evidence base.
