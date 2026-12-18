#!/bin/sh
set -eu
mkdir -p results
for i in frontier decision test14 transitions bounds check_bounds refine study regional; do
 echo "$i"
 python "$i.py"
done
tectonic MANUSCRIPT.tex
tectonic MATHEMATICAL_SUPPLEMENT.tex
