#!/bin/sh
set -eu
cd "$(dirname "$0")"
export MPLCONFIGDIR="$(mktemp -d)"
python scripts/check.py
python plot.py
tectonic main.tex
tectonic supplement.tex
if command -v pandoc >/dev/null; then
 python scripts/word.py
fi
