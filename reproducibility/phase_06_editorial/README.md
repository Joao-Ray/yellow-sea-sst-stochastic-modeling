# Phase 6 editorial candidate, round 1

This candidate branches from the reproducible Phase 5 release at `ba630a241d99b8f7f957c55e20f1ac1d786bb85d`. It changes the structure, interpretation and visual presentation, not any fit, hypothesis test or data. It does not claim that prospective Phase 6 experiments were completed.

- [Manuscript source](MANUSCRIPT.md). Generate PDF and Word with the rebuild commands below.
- [New Figure 4 (vector PDF)](figures/Figure_4.pdf) · [SVG](figures/Figure_4.svg)
- [Review and remaining blockers](REVIEW_R1.md)
- Figure 4 redraws the former Figure 5 central comparison using the existing [anchor-transport table](../phase_05_manuscript/results/anchor_transport.csv). No new data were added. The original source-coverage map remains available in the Phase 5 archive.
- Main plate order uses the original plates 1, 3, 4, 5 (redrawn), 6 and 8. Original plates 2, 7 and 9 are Extended Data 1–3. The other plates are unmodified. The [Phase 5 Supplement](../phase_05_manuscript/Supplement.pdf) remains the companion evidence archive, not a revised supplement.

To rebuild from this checkout, install Python dependencies NumPy, Matplotlib, Pillow and python-docx, a TrueType Liberation Sans or DejaVu Sans font, and either Tectonic or LibreOffice with PyMuPDF. Run:

```bash
python reproducibility/phase_06_editorial/redraw_anchor.py
python reproducibility/phase_06_editorial/build_candidate.py
```

The two scripts use existing versioned source files only. On a read-only home, point `MPLCONFIGDIR` and `TEXMFVAR`/`TEXMFCONFIG` at writable directories.
