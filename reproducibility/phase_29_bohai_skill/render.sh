#!/bin/bash
set -e
python build.py
soffice -env:UserInstallation=file:///tmp/phase29office --headless --convert-to pdf Phase29_CN.docx
python - <<'PY'
import fitz
for page in fitz.open('Phase29_CN.pdf'):
    t=page.get_text()
    print(page.number+1,len(t),t[:32],t[-52:])
PY
