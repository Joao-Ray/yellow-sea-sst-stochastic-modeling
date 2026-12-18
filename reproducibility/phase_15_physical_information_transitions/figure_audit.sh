#!/bin/bash
set -eu
tools=../../.agents/skills/nature-figure/scripts
for f in figures/*.pdf; do
 python "$tools"/audit_pdf_text.py "$f" --min-pt 6
 python "$tools"/audit_figure_collisions.py "$f"
 pdffonts "$f"
done
