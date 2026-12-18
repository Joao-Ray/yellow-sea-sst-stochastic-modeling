#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python -c 'assert __debug__'
for s in comparator/bounds comparator/finalcert comparator/forward lower upper verify18 sensitivity field stress QA; do
 echo "$s"
 python "$s.py"
done
tectonic MANUSCRIPT.tex
tectonic MATHEMATICAL_SUPPLEMENT.tex
