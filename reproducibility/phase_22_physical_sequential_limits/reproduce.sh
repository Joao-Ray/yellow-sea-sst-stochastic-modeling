#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python bounds.py
python directed.py >directed.txt
python validate.py
python stress.py
bash qa.sh >qa.txt
bash paper.sh
