"""Build the editorial candidate from versioned manuscript and figure sources."""
import csv
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "phase_05_manuscript"
ORDER = (1, 3, 4, 5, 6, 8, 2, 7, 9)
NAMES = [*(f"Figure {i}" for i in range(1, 7)),
         *(f"Extended Data Figure {i}" for i in range(1, 4))]
with (BASE / "results/anchor_transport.csv").open(newline="") as stream:
    gate = next(r for r in csv.DictReader(stream)
                if float(r["km"]) == 20 and float(r["h"]) == 3)
captions = json.loads((BASE / "CAPTIONS.json").read_text())
captions[4] = (
    "Station-based error limits fail a necessary holdout check. "
    "a, At 20 km and 3 h, the held-out OISST–AMSR2 RMS separation "
    f"({float(gate['held_span']):.3f} °C) exceeds the sum of the two calibration limits "
    f"({float(gate['budget_sum']):.3f} °C; {gate['held_days']} days across "
    f"{gate['held_platforms']} held platforms). "
    "b, The result has the same direction in all nine distance and time windows. "
    "The windows share observations; they are sensitivity analyses, not independent replications. "
    "The plotted distances are not confidence intervals and do not identify a source of discrepancy. "
    "Source: Phase 5 anchor-transport table, based on Phase 4 iQuam matching."
)
with tempfile.TemporaryDirectory(prefix="sst_phase6_") as tmp:
    os.environ["W"] = tmp
    os.chdir(tmp)
    Path("figures").mkdir()
    shutil.copyfile(HERE / "MANUSCRIPT.md", "MANUSCRIPT.md")
    Path("CAPTIONS.json").write_text(json.dumps([captions[i-1] for i in ORDER]))
    for slot, n in enumerate(ORDER, 1):
        for ext in ("pdf", "png"):
            src = ((HERE / "figures" / f"Figure_4.{ext}") if n == 5 else
                   (BASE / "figures" / f"Figure_{n}.{ext}"))
            Path(f"figures/Figure_{slot}.{ext}").symlink_to(src)
    spec = importlib.util.spec_from_file_location("phase5_builder", BASE / "scripts/build_docs.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    source = build.parse("MANUSCRIPT.md")
    build.make_word(source)
    from docx import Document
    doc = Document("Manuscript.docx")
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and p.text in ("Figure 7", "Figure 8", "Figure 9"):
            p.text = NAMES[int(p.text.split()[-1])-1]
    doc.save("Manuscript.docx")

    latex = build.latex_header().replace("margin=0.9in", "margin=0.60in")
    latex += build.latex_text(source) + "\n"
    for j, (name, cap) in enumerate(zip(NAMES, build.CAPTIONS), 1):
        latex += (r"\clearpage\section*{" + name + "}\n"
                  + r"\begin{center}\includegraphics[width=" + ("183mm" if j == 4 else r"\textwidth")
                  + r",height=.70\textheight,keepaspectratio]{figures/Figure_" + str(j) + r".pdf}\end{center}" + "\n"
                  + r"{\small " + build.tex(cap) + "}\n")
    Path("Manuscript.tex").write_text(latex + r"\end{document}")
    try:
        subprocess.run(["tectonic", "Manuscript.tex"], check=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/office",
                        "--headless", "--convert-to", "pdf", "Manuscript.docx"],
                       check=True, timeout=60)
        # Preserve vector plates rather than carrying over Word's display previews.
        import fitz
        from html import escape
        with fitz.open("Manuscript.pdf") as word_pdf:
            first = next(i for i, page in enumerate(word_pdf)
                         if "Figure 1" in page.get_text().splitlines()[:3])
            assert len(word_pdf) - first == len(NAMES)
            with fitz.open() as vector_pdf:
                vector_pdf.insert_pdf(word_pdf, to_page=first-1)
                for j, (name, cap) in enumerate(zip(NAMES, build.CAPTIONS), 1):
                    page = vector_pdf.new_page(width=612, height=792)
                    page.insert_text((47, 51), name, fontsize=15)
                    with fitz.open(f"figures/Figure_{j}.pdf") as plate:
                        src = plate[0].rect
                        width = min(183 * 72 / 25.4, 550 * src.width / src.height)
                        height = width * src.height / src.width
                        rect = fitz.Rect((612-width)/2, 67, (612+width)/2, 67+height)
                        page.show_pdf_page(rect, plate, 0)
                    spare, scale = page.insert_htmlbox(
                        fitz.Rect(47, 79+height, 565, 747), escape(cap),
                        css="body {font-family: serif; font-size: 10pt; line-height: 1.25;}",
                    )
                    assert spare >= 0 and scale == 1
                    page.insert_text((303, 761), str(first+j), fontsize=9)
                vector_pdf.save("Manuscript_Vector.pdf", garbage=4, deflate=True)
        Path("Manuscript_Vector.pdf").replace("Manuscript.pdf")
    for ext in ("pdf", "docx"):
        shutil.copyfile(f"Manuscript.{ext}", HERE / f"Phase6_Editorial_R1.{ext}")
