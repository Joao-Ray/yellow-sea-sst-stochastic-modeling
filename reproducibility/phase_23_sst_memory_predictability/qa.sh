set -eu
python scripts/plots.py
d=../../.agents/skills/nature-figure/scripts
python "$d/validate_figure.py" scripts/plots.py
for f in figures/Fig*.pdf;do
 python "$d/audit_pdf_text.py" "$f"
 python "$d/audit_figure_collisions.py" "$f"
done
