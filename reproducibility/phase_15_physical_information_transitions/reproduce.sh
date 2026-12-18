#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export XDG_CACHE_HOME="$(mktemp -d)" MPLBACKEND=Agg
export MPLCONFIGDIR="$XDG_CACHE_HOME/mpl"
python --version
python -c 'import numpy,matplotlib,scipy; print(numpy.__version__,matplotlib.__version__,scipy.__version__);assert __debug__'
sha256sum -c inputs.sha256
sha256sum transitions.csv physical.csv rawargo.csv routing.csv density.csv > "$XDG_CACHE_HOME/tables"
for f in transitions package_test bounds check_bounds integrity_check routing physical density field_check; do
 echo "Running $f"
 python "$f.py"
done
sha256sum -c "$XDG_CACHE_HOME/tables"
python figures.py
if test -e ../../.agents/skills/nature-figure/scripts/audit_pdf_text.py; then
 bash figure_audit.sh > qa.txt
 test "$(grep -c 'verdict: PASS' qa.txt)" = 12
else
 echo 'Optional pinned visual audit unavailable. Use the repository installer to rerun it.'
fi
bash build.sh
python - <<'PY'
from pathlib import Path
import fitz
from PIL import Image
for n in range(1,7):
    p='figures/F'+str(n)
    assert '<text' in Path(p+'.svg').read_text()
    for ext in ['png','tiff']:
        with Image.open(p+'.'+ext) as im:
            im.verify()
    assert fitz.open(p+'.pdf').page_count==1
for p in ['main','supplement']:
    with fitz.open(p+'.pdf') as doc:
        t=''.join(page.get_text() for page in doc)
        assert '30.344345180' in t and '048619427' in t
        print(p,len(doc),'pages')
PY
echo 'PASS'
