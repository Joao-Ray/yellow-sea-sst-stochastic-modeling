"""Create editable Word and LaTeX from a single manuscript source."""

import csv
import json
import os
import re
import unicodedata
from pathlib import Path
from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path.cwd()
CACHE = Path(os.environ["W"]) / "phase5_word_images"
CACHE.mkdir(parents=True, exist_ok=True)
CAPTIONS = json.load(open("CAPTIONS.json"))
TEX_REPLACEMENTS = {
    "&": r"\&",
    "%": r"\%",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "$": r"\$",
    "–": "--",
    "—": "---",
    "−": r"\ensuremath{-}",
    "°": r"\ensuremath{^\circ}",
    "²": r"\ensuremath{^2}",
    "³": r"\ensuremath{^3}",
    "⁻": r"\ensuremath{{}^{-}}",
    "¹": r"\ensuremath{^1}",
    "ᵀ": r"\ensuremath{^{\top}}",
    "ᵢ": r"\ensuremath{_i}",
    "ⱼ": r"\ensuremath{_j}",
    "₀": r"\ensuremath{_0}",
    "₁": r"\ensuremath{_1}",
    "₂": r"\ensuremath{_2}",
    "ₖ": r"\ensuremath{_k}",
    "Δ": r"\ensuremath{\Delta}",
    "τ": r"\ensuremath{\tau}",
    "κ": r"\ensuremath{\kappa}",
    "δ": r"\ensuremath{\delta}",
    "φ": r"\ensuremath{\phi}",
    "ψ": r"\ensuremath{\psi}",
    "ε": r"\ensuremath{\epsilon}",
    "σ": r"\ensuremath{\sigma}",
    "μ": r"\ensuremath{\mu}",
    "α": r"\ensuremath{\alpha}",
    "ρ": r"\ensuremath{\rho}",
    "Σ": r"\ensuremath{\sum}",
    "√": r"\ensuremath{\surd}",
    "≤": r"\ensuremath{\le}",
    "≥": r"\ensuremath{\ge}",
    "≠": r"\ensuremath{\ne}",
    "‖": r"\ensuremath{\Vert}",
    "·": r"\textperiodcentered{}",
    "∇": r"\ensuremath{\nabla}",
    "∂": r"\ensuremath{\partial}",
    "×": r"\ensuremath{\times}",
    "‘": "`",
    "’": "'",
    "“": "``",
    "”": "''",
    "⁰": "0",
    "⁽": "(",
    "⁾": ")",
    "ɔ": "o",
    "ò": r"\`{o}",
    "ñ": r"\~{n}",
    "é": r"\'{e}",
    "ê": r"\^{e}",
}
UNHANDLED = set()


def tex(x):
    out = []
    for c in x:
        if c in TEX_REPLACEMENTS:
            out.append(TEX_REPLACEMENTS[c])
        elif c.isascii():
            out.append(c)
        else:
            UNHANDLED.add(c)
            out.append(
                unicodedata.normalize("NFKD", c)
                .encode("ascii", "ignore")
                .decode("ascii")
            )
    return "".join(out)


def parse(name):
    lines = Path(name).read_text().splitlines()
    return [x for x in lines if x.strip()]


def latex_header():
    return r"""\documentclass[11pt,letterpaper]{article}
\usepackage[margin=0.9in]{geometry}
\usepackage[OT1]{fontenc}
\renewcommand{\rmdefault}{cmr}
\usepackage{amsmath,amssymb,graphicx,booktabs}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\setlength{\emergencystretch}{2em}
\raggedbottom
\begin{document}
"""


def latex_text(lines):
    parts = []
    for line in lines:
        if line.startswith("# "):
            parts.append(
                r"\begin{center}{\LARGE\bfseries " + tex(line[2:]) + r"}\end{center}"
            )
        elif line.startswith("## "):
            if line == "## References":
                parts.append(r"\clearpage")
            parts.append(r"\section*{" + tex(line[3:]) + "}")
        elif line.startswith("### "):
            parts.append(r"\subsection*{" + tex(line[4:]) + "}")
        elif line.startswith("[E] "):
            parts.append(r"\[" + line[4:] + r"\]")
        else:
            parts.append(tex(line))
    return "\n\n".join(parts)


def tables():
    specs = [
        (
            "Daily simulation",
            "daily",
            ["scenario", "method", "coverage", "wrong", "correct", "abstain", "width"],
            24,
        ),
        (
            "Geographic comparisons",
            "regions",
            ["region", "mode", "aging", "support", "D", "D_alt", "CI_lo", "CI_hi", "p"],
            22,
        ),
        (
            "2025 prediction intervals",
            "intervals",
            ["method", "event", "cell_days", "coverage", "width", "interval_score"],
            18,
        ),
        (
            "Calibration transport",
            "anchor_transport",
            ["km", "h", "budget_sum", "held_span", "min_common_scale", "held_days"],
            14,
        ),
        (
            "Monthly heat diagnostics",
            "marine",
            [
                "month",
                "eligible",
                "cold_stratified",
                "storage_degC_day",
                "advection_degC_day",
                "effective_flux_W_m2",
            ],
            19,
        ),
    ]
    rename = {
        "scenario": "Scenario",
        "method": "Method",
        "coverage": "Cover.",
        "wrong": "Wrong",
        "correct": "Correct",
        "abstain": "Abstain",
        "width": "Width",
        "region": "Region",
        "mode": "Mode",
        "aging": "Age",
        "support": "Support",
        "D_alt": "Alt. D",
        "CI_lo": "Lo.",
        "CI_hi": "Hi.",
        "cell_days": "Cell-days",
        "interval_score": "IS",
        "event": "Event",
        "p": "p",
        "month": "Month",
        "eligible": "Valid",
        "cold_stratified": "Cold/strat.",
        "storage_degC_day": "Storage",
        "advection_degC_day": "Advection",
        "effective_flux_W_m2": "Eff. flux",
        "budget_sum": "Budget",
        "held_span": "Held RMS",
        "min_common_scale": "Min. scale",
        "held_days": "Days",
    }

    def fmt(v):
        if v is None or v == "":
            return "–"
        try:
            x = float(v)
        except ValueError:
            return v.replace("_", " ").replace("Yellow–Bohai", "Yellow–Bohai")
        return f"{x:.4f}" if "." in v or "e-" in v else v

    out = []
    for title, stem, cols, count in specs:
        rows = list(csv.DictReader(open(f"results/{stem}.csv")))
        for begin in range(0, len(rows), count):
            out += [
                r"\clearpage",
                r"\subsection*{"
                + tex(title)
                + f" ({begin + 1}--{min(begin + count, len(rows))} of {len(rows)})"
                + "}",
                r"\small",
                r"\begin{tabular}{" + ("ll" + "r" * (len(cols) - 2)) + "}",
                r"\toprule",
                " & ".join(tex(rename.get(k, k)) for k in cols) + r" \\",
                r"\midrule",
            ]
            out += [
                " & ".join(tex(fmt(r.get(k))) for k in cols) + r" \\"
                for r in rows[begin : begin + count]
            ]
            out += [r"\bottomrule", r"\end{tabular}", r"\normalsize"]
    return "\n".join(out)


def add_footer(doc):
    p = doc.sections[0].footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    p._p.append(field)


def make_word(lines):
    doc = Document()
    section = doc.sections[0]
    for side in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(section, side, Inches(1))
    for st in [
        "Normal",
        "Title",
        "Subtitle",
        "Heading 1",
        "Heading 2",
        "Caption",
        "Footer",
    ]:
        s = doc.styles[st]
        s.font.name = "Times New Roman"
        s.font.color.rgb = RGBColor.from_string("000000")
        s.font.size = Pt(
            {
                "Title": 19,
                "Subtitle": 14,
                "Heading 1": 15,
                "Heading 2": 12,
                "Caption": 10.5,
                "Footer": 10,
            }.get(st, 12)
        )
    # Remove the template's inherited title rule and heavy caption styling.
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/*"):
        border.set(qn("w:val"), "nil")
    doc.styles["Caption"].font.bold = False
    doc.styles["Caption"].font.italic = False
    for name in [
        "Title",
        "Subtitle",
        "Heading 1",
        "Heading 2",
        "Normal",
        "Caption",
        "Footer",
    ]:
        fonts = doc.styles[name].element.xpath("./w:rPr/w:rFonts")
        for elem in fonts:
            for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
                elem.attrib.pop(qn("w:" + attr), None)
    normal = doc.styles["Normal"].paragraph_format
    normal.space_after = Pt(6)
    normal.line_spacing = 1.1
    for line in lines:
        if line.startswith("# "):
            doc.add_paragraph(line[2:], "Title")
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            doc.add_heading(line[4:], level=2)
        elif line.startswith("Evidence from"):
            doc.add_paragraph(line, "Subtitle")
        else:
            doc.add_paragraph(line)
    for i, caption in enumerate(CAPTIONS, 1):
        doc.add_page_break()
        head = doc.add_heading(f"Figure {i}", level=1)
        head.paragraph_format.space_before = Pt(0)
        with Image.open(f"figures/Figure_{i}.png") as im:
            im.thumbnail((1220, 1220), Image.Resampling.LANCZOS)
            img = CACHE / f"plate_{i}.jpg"
            im.convert("RGB").save(img, quality=87, subsampling=0, optimize=True)
            width = min(6.5, 6.2 * im.width / im.height)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(img), width=Inches(width))
        doc.add_paragraph(caption, style="Caption")
    add_footer(doc)
    doc.core_properties.title = lines[0][2:]
    doc.core_properties.subject = "SST forecast ranking and observational uncertainty"
    doc.core_properties.author = ""
    doc.save("Manuscript.docx")


def main():
    ms = parse("MANUSCRIPT.md")
    si = parse("SUPPLEMENT.md")
    figures = []
    for i, caption in enumerate(CAPTIONS, 1):
        figures.extend(
            [
                r"\clearpage",
                rf"\section*{{Figure {i}}}",
                rf"\begin{{center}}\includegraphics[width=\textwidth,height=.70\textheight,keepaspectratio]{{figures/Figure_{i}.pdf}}\end{{center}}",
                r"{\small " + tex(caption) + "}",
            ]
        )
    Path("Manuscript.tex").write_text(
        latex_header() + latex_text(ms) + "\n" + "\n".join(figures) + r"\end{document}"
    )
    Path("Supplement.tex").write_text(
        latex_header() + latex_text(si) + "\n" + tables() + r"\end{document}"
    )
    make_word(ms)
    print("Unmapped characters:", sorted(UNHANDLED))


if __name__ == "__main__":
    main()
