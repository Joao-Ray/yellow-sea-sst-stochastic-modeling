#!/bin/bash
set -e
python build.py
soffice -env:UserInstallation=file:///tmp/phase27office --headless --convert-to pdf Phase27_CN.docx
python - <<'PY'
import fitz
for page in fitz.open('Phase27_CN.pdf'):
    t=page.get_text()
    print(page.number+1,len(t),t[:32],t[-52:])
PY
