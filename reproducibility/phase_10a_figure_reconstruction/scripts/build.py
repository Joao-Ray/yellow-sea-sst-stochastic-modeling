"""Integrate the new plates into the Phase 10 scientific text and build editable documents."""
from pathlib import Path
import subprocess
import tempfile

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
import pymupdf as fitz

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent / "phase_10_integrated_manuscript"
FIG = HERE / "figures"
captions = (HERE / "CAPTIONS.txt").read_text().splitlines()
assert len(captions) == 8
titles = ["Ocean context and observation support", "Reference and forecast differences",
          "Sparse EOF recovery", "Virtual multi-instrument experiment",
          "A risk–cost phase diagram", "Budget paths and failure mechanisms",
          "Monthly SST and vertical structure", "Regional comparison"]
B4 = {
    1: ([1], "Basin-scale bathymetry and native products delimit the 0.25° forecast support."),
    2: ([1], "A common-date forecast and reference comparison adds both signed errors and a separate product contrast."),
    3: ([3], "Rank 20 is estimated at 24 disclosed sites; the archived rank-five example is retained as a control."),
    4: ([4], "Five staged snapshots connect the virtual instrument paths to the daily feasible score interval."),
    5: ([2], "The archived disclosure cost accompanies a calculated Gaussian risk and minimum-cost surface."),
    6: ([5, 6], "Budget-indexed replay, the original endpoints and the distinct failure model remain visible."),
    7: ([], "New monthly reanalysis fields and native-depth profiles document seasonal and vertical context."),
    8: ([7], "Native regional fields locate both fixed windows and their unresolved moving-network decisions."),
}


def manuscript():
    s = (BASE / "MANUSCRIPT.md").read_text()
    s = s.replace("(Fig. 1).", "(Figs. 1 and 2).", 1)
    s = s.replace("benchmark (Fig. 2)", "benchmark (Fig. 5f)")
    s = s.replace("comparison (Fig. 5)", "comparison (Fig. 6e)")
    s = s.replace("fixed (Fig. 6)", "fixed (Fig. 6f)")
    s = s.replace("target (Fig. 7)", "target (Fig. 8c)")
    s = s.replace("## Robust sequential observation", """Figure 5a–e adds an exact, fixed-sample sensitivity analysis in a scalar Gaussian analogue. If n observations have noise standard deviation σ and correlation ρ, their mean has variance σ²[ρ + (1−ρ)/n]. We consider an unknown common additive offset of magnitude at most B and a practical tie band of ±0.1 °C. For a symmetric threshold h the worst false-declaration probability over the tie band occurs at the largest admissible mean magnitude, 0.1 + B. The threshold solves the sum of the two Gaussian tail probabilities at that mean at level 0.05. For a positive true effect d outside the tie band, the lowest correct-declaration probability occurs at mean d − B. A paired reading removes B and adds independent reference variance 0.08²/n at an extra unit per read. For each evaluated parameter combination we find the smallest integer n meeting 80% worst-case correct declarations. Correlation leaves a variance floor even when observations are numerous. The scalar temperature effect in this exercise differs from D, whose unit is °C², and the rule is specific to a fixed sample size.

## Robust sequential observation""")
    s = s.replace("## Results\n", """## Results

### Shelf environment and product support

Native HYCOM and GLORYS12 fields place the forecast grid in the wider Yellow–Bohai system (Fig. 1). Differences between the frozen forecasts are spatially heterogeneous. On 15 August 2024 OISST, OSTIA and HYCOM differed even at shared centres (Fig. 2j–l). The products have different grids and temporal supports. This diagnostic does not establish which product was closer to a seawater measurement. The magnitude and sign of q determine where those discrepancies could affect the score contrast.
""")
    s = s.replace("### Shared residuals defeated conditional risk control", """Rebuilding the catalogue using released 2023 OISST and the archived forecast panel allows the declaration and stopping curves to be evaluated across budgets (Fig. 6a–d). These are prefixes of paths from the 32-unit policy. Under the injected shift the replay reached 19.42% false declarations for raw acquisition and 0.04% for paired adaptive acquisition. At cap 32 the replay's paired adaptive correct fraction is 81.36%. The original frozen forecast cache is absent from the release, and the raw shifted and paired sign endpoints are sensitive to this reconstruction of the inputs. Figure 6e and the preceding paragraphs retain the original benchmark estimates. In the matched paired comparison the observation cost and calibration model stay fixed, so changing the ranking rule isolates acquisition order within the simulator.

### Shared residuals defeated conditional risk control""")
    s = s.replace("### Regional coverage and mobile sensing", """The single-day rank-20 example in Fig. 3 separates score error after station-limited estimation from the omitted projection component visible only in a withheld reference. Its narrow model-conditional coefficient uncertainty cannot be interpreted as the empirically calibrated score radius. The retained basis explains nearly all 2023 training variance while spatial errors in the target direction persist.

### Regional coverage and mobile sensing""")
    s = s.replace("## Discussion", """The spatial replay shows why the network continues to abstain (Fig. 4). A few observations tighten marginal bounds, while many cells remain close to the original 38 °C range. A handful of timely constraints cannot rule out both practical classes over the broad admissible box. This result applies to the virtual network and reference setup.

Seasonal GLORYS12 departures and two profiles document the contrast between the more vertically uniform winter temperature and the stratified August shelf (Fig. 7). These retrospective reanalysis fields provide physical context. They do not test whether the vertical structure caused a change in observation value.

## Discussion""")
    s = s.replace("The accompanying research branch contains source tables, protocol hashes, analysis scripts, figure data and a mathematical supplement.",
                  "The research branch contains figure source arrays, protocol hashes, analysis scripts and a mathematical supplement. Phase 10A adds native ETOPO1 bathymetry, HYCOM and GLORYS12 fields, same-date nearest-native product diagnostics, and a public-input budget replay.")
    s = s.replace("Public tables support a narrower audit.",
                  "The published Phase 10 results and Phase 10A catalogue replay keep their separate provenance and endpoint tables.")
    return s


def escape(s):
    chars = {"%": r"\%", "&": r"\&", "_": r"\_", "#": r"\#", "−": "$-$",
             "°": r"$^\circ$", "²": r"$^2$", "ᵀ": r"$^T$", "ᵢ": r"$_i$", "ₜ": r"$_t$",
             "′": "$'$", "″": "$''$", "≤": r"$\leq$", "≥": r"$\geq$", "±": r"$\pm$",
             "μ": r"$\mu$", "ρ": r"$\rho$", "σ": r"$\sigma$", "α": r"$\alpha$",
             "β": r"$\beta$", "η": r"$\eta$", "ε": r"$\varepsilon$", "×": r"$\times$",
             "–": "--", "—": "---", "’": "'", "ò": r"\`{o}"}
    return "".join(chars.get(ch,ch) for ch in s)


def text_document(text, stem):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.left_margin = sec.right_margin = Mm(13.5)
    sec.top_margin = sec.bottom_margin = Mm(17)
    normal = doc.styles["Normal"]
    normal.font.name = "Cambria"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.10
    capsty = doc.styles["Caption"]
    capsty.font.name = "Cambria"
    capsty.font.size = Pt(8.4)
    capsty.font.italic = False
    capsty.font.color.rgb = RGBColor.from_string("192933")
    capsty.paragraph_format.line_spacing = 1.06
    page = OxmlElement("w:fldSimple")
    page.set(qn("w:instr"),"PAGE")
    sec.footer.paragraphs[0]._p.append(page)
    tex = [r"\documentclass[10pt,a4paper]{article}",
           r"\usepackage[left=13.5mm,right=13.5mm,top=17mm,bottom=17mm]{geometry}",
           r"\usepackage[OT1]{fontenc}\usepackage{amsmath,amssymb,graphicx}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\raggedbottom\sloppy",
           r"\begin{document}"]
    for line in text.splitlines():
        if not line:
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            name = line.lstrip("# ")
            doc.add_heading(name, level-1)
            tex.append([r"{\LARGE\bfseries ",r"\section*{",r"\subsection*{"][level-1]+escape(name)+"}\n")
        else:
            doc.add_paragraph(line)
            tex.append(escape(line)+"\n")
    if stem == "UPDATED_MANUSCRIPT":
        for i, (name,caption) in enumerate(zip(titles,captions),1):
            doc.add_page_break()
            doc.add_picture(str(FIG / f"F{i}.png"),width=Mm(183))
            paragraph = doc.add_paragraph(style="Caption")
            paragraph.add_run(f"Figure {i} | {name}. ").bold = True
            paragraph.add_run(caption)
            tex.append(r"\clearpage\noindent\includegraphics[width=183mm]{figures/F"+str(i)+
                       r".pdf}\par\vspace{2mm}{\small\textbf{Figure "+str(i)+" | "+escape(name)+
                       ".} "+escape(caption)+r"\par}")
    tex.append(r"\end{document}")
    source = HERE / f"{stem}.tex"
    source.write_text("\n".join(tex)+"\n")
    doc.save(HERE / f"{stem}.docx")
    with tempfile.TemporaryDirectory() as out:
        subprocess.run(["xelatex","-interaction=nonstopmode","-halt-on-error",
                        f"-output-directory={out}",source.name],cwd=HERE,check=True)
        (HERE / f"{stem}.pdf").write_bytes((Path(out)/f"{stem}.pdf").read_bytes())


def plates():
    atlas = fitz.open()
    paper = fitz.open(HERE / "UPDATED_MANUSCRIPT.pdf")
    for page in range(len(paper)-8,len(paper)):
        atlas.insert_pdf(paper,from_page=page,to_page=page)
    atlas.set_metadata({"title":"Phase 10A Figure Atlas","subject":"Eight figure plates with full scientific captions"})
    atlas.save(HERE / "FIGURE_ATLAS.pdf",garbage=4,deflate=True)
    compare = fitz.open()
    for i in range(1,9):
        prior, note = B4[i]
        page = compare.new_page(width=1050,height=738)
        page.insert_text((30,36),f"Figure {i} | {titles[i-1]}",fontsize=17,fontname="hebo")
        page.insert_text((30,63),"Phase 10 baseline",fontsize=10,fontname="hebo")
        page.insert_text((505,63),"Phase 10A reconstruction",fontsize=10,fontname="hebo")
        page.draw_line((485,67),(485,699),color=(.76,.78,.78),width=.6)
        for j, old in enumerate(prior):
            yy=106+j*205
            page.insert_text((31,yy-11),f"Original Figure {old}",fontsize=9,color=(.30,.35,.37))
            with fitz.open(BASE/"figures"/f"F{old}.pdf") as src:
                page.show_pdf_page(fitz.Rect(30,yy,467,yy+180),src,0)
        if not prior:
            page.insert_text((30,112),"No dedicated seasonal or vertical plate in Phase 10.",fontsize=10)
        with fitz.open(FIG/f"F{i}.pdf") as src:
            page.show_pdf_page(fitz.Rect(507,78,1020,646),src,0)
        page.insert_textbox(fitz.Rect(31,548,454,680),note,fontsize=10,lineheight=1.32)
        page.insert_text((30,712),"Widths are fitted to this landscape comparison. Use FIGURE_ATLAS.pdf for the 183 mm plates.",
                         fontsize=8,color=(.30,.35,.37))
    compare.set_metadata({"title":"Phase 10A before and after","subject":"Side-by-side vector review"})
    compare.save(HERE/"FIGURE_BEFORE_AFTER.pdf",garbage=4,deflate=True)


if __name__ == "__main__":
    text = manuscript()
    (HERE / "UPDATED_MANUSCRIPT.md").write_text(text)
    text_document(text,"UPDATED_MANUSCRIPT")
    plates()
