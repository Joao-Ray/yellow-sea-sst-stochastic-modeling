#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p qa figures
python validate_figure.py plot.py | tee qa/source.txt
python plot.py
python assemble.py
cp SST-Phase20-Manuscript.pdf main.pdf
cp SST-Phase20-Figures.pdf Figures.pdf
cp qa/Fig*.alignment.* figures/
cat qa/source.txt qa/Fig*.audit*.txt > figures/QA.txt
