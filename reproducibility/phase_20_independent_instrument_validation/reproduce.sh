#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
casts="${1:-../phase_19/ocean_physics/casts.csv}"
# Keep the earlier analysis and its legacy plots separate from the revised plates.
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cp analyze.py audit_panel_alignment.py "$scratch/"
python "$scratch/analyze.py" --casts "$casts" | tee "$scratch/RUN_LOG.txt"
python - "$scratch/source_data" <<'PY'
import csv, math, sys
from pathlib import Path
def same(x,y):
    if x==y: return True
    try: return math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-12)
    except ValueError: return False
for path in sorted(Path('source_data').glob('*.csv')):
    with path.open() as a, (Path(sys.argv[1])/path.name).open() as b:
        for n,(x,y) in enumerate(zip(csv.reader(a),csv.reader(b),strict=True),1):
            if len(x)!=len(y) or not all(same(u,v) for u,v in zip(x,y)):
                raise ValueError(f'{path} line {n} differs from the archived analysis')
    print('Verified',path)
PY
bash render.sh
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex
