set -eu
export MPLCONFIGDIR="$(mktemp -d)" XDG_CACHE_HOME="$(mktemp -d)" SOURCE_DATE_EPOCH=1797638400
python plot.py
d=../../.agents/skills/nature-figure/scripts
python "$d/validate_figure.py" plot.py
for i in Fig?.pdf; do
 python "$d/audit_pdf_text.py" "$i"
 python "$d/audit_figure_collisions.py" "$i"
done
