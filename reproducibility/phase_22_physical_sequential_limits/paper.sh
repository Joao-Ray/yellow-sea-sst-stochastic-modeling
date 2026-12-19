set -eu
export XDG_CACHE_HOME="$(mktemp -d)" SOURCE_DATE_EPOCH=1797638400
pandoc MANUSCRIPT.md -f markdown-smart --pdf-engine=xelatex -V mainfont='DejaVu Serif' -V geometry:margin=20mm -V papersize=a4 -V fontsize=10pt -o Manuscript.pdf
