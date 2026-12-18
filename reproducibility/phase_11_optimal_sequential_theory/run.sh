#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1
PYTHON=${PYTHON:-python3}
"$PYTHON" scripts/inherit.py > logs/inheritance.txt
"$PYTHON" scripts/residual.py > logs/residual.txt
"$PYTHON" scripts/frontier.py > logs/frontier.txt
"$PYTHON" scripts/attain.py > logs/attain.txt
for arg in weak strong separated; do
  "$PYTHON" scripts/decision.py --"$arg" > logs/"$arg".txt
done
"$PYTHON" scripts/certificate.py > logs/certificate.txt
"$PYTHON" scripts/check.py > logs/check.txt
tectonic -X compile --only-cached THEORY.tex > logs/build.txt 2>&1
