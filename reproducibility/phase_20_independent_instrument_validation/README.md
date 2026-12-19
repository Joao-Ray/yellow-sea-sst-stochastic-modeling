# Phase 20 | Independent instrument validation and joint correlation

[Manuscript](main.pdf) · [Figure collection](Figures.pdf) · [Mathematical supplement](supplement.pdf) · [中文总结](EXECUTIVE_SUMMARY_CN.md) · [Download the figure sources](SST-Phase20-Figure-Source.zip)

The revised manuscript keeps pages 1–4 intact. Pages 5–7 contain six two-panel figures with updated captions. The text and proofs describe a model-specific result. Figure 4 covers a proposed instrument experiment and analytic sensitivity calculations. Figure 6 revisits historical Argo observations. Independent calibration remains unverified.

## Reading and reproduction

- [Editable manuscript](main.tex), [proof sources](supplement.tex), [evidence matrix](CLAIM_EVIDENCE_MATRIX.csv) and [instrument protocol](INSTRUMENT_VALIDATION_PROTOCOL.md).
- [Artwork](figures/) in vector PDF and SVG, plus 600 dpi PNG and TIFF. [Plotting script](plot.py), [source tables](source_data/), [rendered checks](figures/QA.txt) and [file checksums](SHA256SUMS).
- Run `bash render.sh` with Python 3.12 and the packages in requirements-figures.txt to rebuild the plates and assemble the manuscript from the archived first four pages. The release uses Arial. If another font is substituted, inspect the rendered figures again.
- Run `bash reproduce.sh` for the analysis as well. It checks the frozen Phase 19 cast table, runs the historical analysis in isolation, checks all eight tables against the archive and rebuilds the revised figures. Pass a cast-table path as the first argument to override the default. PDFLaTeX is required for the final supplementary document step. The standalone figure bundle contains its own README.
- Original Phase 20 draft [PDF](original.pdf) and [TeX](original.tex) at [866b1eed](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/commit/866b1eed901001e710b2a7f0520eca2a9b06de3c). Historical review logs refer to this initial build. Phase 19 baseline `4d8a433cfc44d071a43468c6ff13918d8ab23f30` remains unchanged.
