#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export XDG_CACHE_HOME="$(mktemp -d)" MPLCONFIGDIR="$(mktemp -d)"
export SOURCE_DATE_EPOCH=1797638400
python -c 'import sys; print(sys.version); sys.exit(0 if __debug__ else 1)'
python scripts/certificate.py > results/certificate.txt
python scripts/failure.py > results/failure.txt
python tests/audit_failure.py
python scripts/envelope.py
python tests/audit_crosscheck.py > results/audit_crosscheck.txt
python tests/audit18.py > results/audit18.txt
python experiments/policy.py
python experiments/control.py
python experiments/paths.py > results/derivative.txt
python experiments/models.py
python scripts/spectral_limits.py
python ocean_physics/exchange.py
python ocean_physics/check.py
python calibration/audit.py
python validation/design.py
python validation/uncertain.py
python scripts/figures.py > figures/QA.txt
if [[ "${1:-}" != --science-only ]]; then
  cd manuscript
  for f in main supplement; do
    pdflatex -interaction=batchmode -halt-on-error "$f.tex"
    if [[ $f == main ]]; then bibtex main; fi
    pdflatex -interaction=batchmode -halt-on-error "$f.tex"
    pdflatex -interaction=batchmode -halt-on-error "$f.tex"
    if grep -E 'Overfull|undefined references|Citation .*undefined' "$f.log"; then exit 1; fi
    pdfinfo "$f.pdf" | grep Pages
  done
fi
echo PASS
