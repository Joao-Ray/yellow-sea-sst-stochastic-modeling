#!/bin/sh
set -eu
for name in bounds refine audit cert verify finalcert forward ocean compare; do
 echo "$name"
 python "$name.py"
done
tectonic PAPER.tex
