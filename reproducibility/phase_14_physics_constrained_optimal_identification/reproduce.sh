#!/bin/bash
set -eu
cd "$(dirname "$0")"
export MPLCONFIGDIR=/tmp/mpl14
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=../../.agents/skills/nature-figure/scripts
python inputs.py
python verify.py
python policies.py
python figures.py
python "$PYTHONPATH/validate_figure.py" figures.py
for f in fig/*.pdf; do
 python "$PYTHONPATH/audit_pdf_text.py" "$f"
 python "$PYTHONPATH/audit_figure_collisions.py" "$f"
done
