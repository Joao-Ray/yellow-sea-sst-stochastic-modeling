#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
python analysis.py
python decision.py
export PYTHONPATH="${NATURE_SCRIPTS:-.}:${PYTHONPATH:-}"
python figures.py
if [ -n "${NATURE_SCRIPTS:-}" ]; then
 for f in fig/*.pdf; do python "$NATURE_SCRIPTS/audit_figure_collisions.py" "$f"; done
fi
for f in math paper; do pdflatex -interaction=nonstopmode -halt-on-error "$f.tex"; done
