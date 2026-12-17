# Phase 6A | Yellow–Bohai SST forecast figures

[English manuscript](MANUSCRIPT.pdf) · [Editable manuscript](MANUSCRIPT.md) · [Supplement](SUPPLEMENT.pdf) · [中文总结](SUMMARY_ZH.md)

This branch integrates the latest Phase 6 scientific and editorial heads. It preserves their underlying releases and the Phase 1–5 history. The new research review contains six main and six Extended Data figures. Each has a 183 mm vector PDF, an editable-text SVG and a 500 dpi PNG in [figures](figures/). [Captions](CAPTIONS.md) state the estimands, support, uncertainty and provenance.

| Review artifact | Contents |
| --- | --- |
| [Original audit](FIGURE_AUDIT.csv) | 20 separately scored figure designs with all rendered versions indexed |
| [Design reference](FIGURE_DESIGN_REFERENCE.md) | 22 full-text figure references and design analysis |
| [Nature production checks](NATURE_FIGURE_STYLE_GUIDE.md) | Scientific map, plotting and typography specifications |
| [Review versions](FIGURE_BEFORE_AFTER_REPORT.md) | Baseline and six review rounds with changes and open issues |
| [Scientific review](SCIENTIFIC_REVIEW_REPORT.md) | Conditional theory, counterexamples, ocean evidence, limitations and internal screening |
| [Final scorecard](FINAL_FIGURE_SCORECARD.csv) | Ten 100-point criteria per display item |
| [Source data](source_data/README.md) | Plotted fields, intervals and provenance |
| [Validation](VALIDATION.json) | Scientific invariants, typography, physical dimensions and publication PDFs |

## Reproduce

Run these commands inside this directory with Python 3.11+ and an installed Arial family (or pass its local directory). Use Pandoc and XeLaTeX for the article. No provider downloads are needed to render the published figures.

```bash
python -m pip install -r requirements.txt
python scripts/plot_figures.py --font-dir /path/to/arial/fonts
python scripts/build_manuscript.py --scratch /path/to/work/typesetting
python scripts/check_release.py
(cd source_data && sha256sum -c SHA256SUMS)
```

The optional source preparation scripts document how to re-extract data, including public Natural Earth archives and new ARCO/Argo slices. The raw archive and source figure versions from earlier phases are linked by their Git ancestry. This is a research manuscript and internal editorial assessment.
