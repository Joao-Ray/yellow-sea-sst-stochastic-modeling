#!/bin/bash
set -eu
python appendix.py
xelatex -interaction=nonstopmode -halt-on-error supplement.tex >/dev/null
xelatex -interaction=nonstopmode -halt-on-error supplement.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
if grep -E 'Missing character|Overfull|undefined' main.log supplement.log; then exit 1; fi
