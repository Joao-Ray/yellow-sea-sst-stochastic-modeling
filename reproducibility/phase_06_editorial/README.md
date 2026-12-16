# Phase 6 editorial package: current review copy

[10-page manuscript PDF](Phase6_Editorial_R5.pdf) · [Editable Word](Phase6_Editorial_R5.docx) · [Manuscript source](MANUSCRIPT_R4.md) · [Display-item inventory](R4_DISPLAY_ITEMS.md) · [Next evidence needed](VALIDATION_HANDOFF_R5.md)

The PDF contains four main figures and was checked for text extraction and vector figure contents. Figure 2 originated in the pinned cloud manuscript; the other three are editorial vector redraws, including verified paired and risk-calibration diagnostics. The Word uses figure previews for editing; the vector source versions remain linked in the display inventory. The cloud manuscript and supplement remain unchanged; this package is not submitted or endorsed by a journal.

Internal Nature-style screening remains **68/100**. At the end of the current editing pass, the central limitations require new evidence rather than more length or another visualization: an independent target-compatible reference, and a frozen external evaluation. An isolated branch records [the paired comparison](REVIEW_R2.md), [the calibration stress test](REVIEW_R3.md) and their integration. The R1 manuscript under MANUSCRIPT.md is a historical candidate; it is not the latest source.

## Rebuild

Obtain the original science-release directory at `f0816e4539be1eae88c6238bd9d94d1cbc862bf3` (it contains `figures/Figure_2.pdf`). With Python PyMuPDF, Pandoc, Inkscape and LibreOffice installed, run:
```bash
python build_r5.py /path/to/phase_06_scientific_breakthrough /path/to/output
```
This produces a fresh render; metadata and object ordering can vary by software version. Release artifact SHA-256:
- PDF: `d45dd0e0c1937becf6b280f7e7d88f3700b0a2b7b01a14389935f74aa3ffc71c`
- DOCX: `fe91d25bbb9bd66ae121bfa36e7586f5ed12a602c0a7129a85fb851c77c66e0f`
