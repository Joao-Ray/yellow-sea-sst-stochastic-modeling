# Phase 20 | Independent instrument validation and joint correlation
Frozen baseline: commit 4d8a433cfc44d071a43468c6ff13918d8ab23f30, research/phase-19-robust-physical-information-limits. All prior records are inherited without modification. This directory is a research extension, not a validated instrument campaign.

- English manuscript: main.pdf and main.tex, full Markdown manuscript; mathematical supplement: supplement.pdf and supplement.tex (inputs are the two proof files).
- Mathematical advance, targeted literature audit and separate mathematical reviews; explicit full-menu infeasibility and restricted risk/cost certificates.
- Instrument protocol, unfilled registry, independent metrology audit, pilot design and quote worksheet.
- Retrospective ocean constraint comparison, evidence matrix, reviews and responses.
- Six figures (editable PDF/SVG and 300 dpi PNG), source_data, analytic plotting and diagnostic code. Figure 4 is a proposed rotation, not experimental evidence. Figure 6 is an inherited-platform reanalysis.
- Run bash reproduce.sh from this directory with pinned Phase 19 cast table present. Use Python 3.12 and requirements.txt; standard PDFLaTeX with amsmath, graphicx, geometry and hyperref. An alternate exact cast table can be passed as the argument; script verifies its frozen SHA256. Figures and CSV deterministic up to renderer/software version and PDF metadata. Do not overwrite original raw input. Run log and QA retained.
- Nature workflows and provenance documented in NATURE_SKILLS_LOG.md. Internal review only; not submission-ready.
