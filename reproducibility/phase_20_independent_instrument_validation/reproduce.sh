#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python analyze.py --casts "${1:-../phase_19/ocean_physics/casts.csv}" | tee RUN_LOG.txt
for f in figures/Fig[1-6].pdf; do python audit_figure_collisions.py "$f" --strict; done > figures/QA.txt
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex
