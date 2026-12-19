set -eu
python scripts/paper.py
cd manuscript
pandoc full.md -s -f markdown-smart -V mainfont='DejaVu Serif' -V geometry:margin=25mm -o Manuscript_JOUC.tex
soffice -env:UserInstallation=file://$(mktemp -d) --headless --convert-to pdf --outdir . *.docx
