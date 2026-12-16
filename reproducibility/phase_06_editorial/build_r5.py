"""Build the R5 review PDF and editable Word from Phase 6 R4 Markdown."""
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import subprocess
import sys
from html import escape
import fitz

HERE = Path(__file__).resolve().parent
HEAD = sys.argv[1] if len(sys.argv) > 1 else None
if not HEAD:
    raise SystemExit("Pass the local Phase 6 release directory (contains figures/Figure_2.pdf).")
SOURCE = Path(HEAD).resolve()
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE
OUT.mkdir(exist_ok=True, parents=True)
CAPTIONS = (
    "Calibration limits compared with held-out OISST–AMSR2 separation (°C RMS). At 20 km and 3 h, the two limits sum to 2.401 °C versus a held distance of 3.066 °C. All nine matching windows fail this necessary check on shared data; they are not independent replications.",
    "Retrospective prediction of the change in forecast-loss contrast between OISST and AMSR2. The held-year comparison uses 333 common nights. Physical inputs are reanalysis fields; visible area and forecast disagreement are diagnostics rather than a demonstrated operational forecast.",
    "Exploratory Mediterranean product-switch comparison on the same 36 cells and 1,096 dates. Positive loss contrast favours ExtraTrees. Error bars are pointwise 95% intervals from a 60-day paired circular-block bootstrap. The paired change excludes zero, while both individual intervals include zero.",
    "Known-truth Gaussian simulation. The methods were separately calibrated to the same nominal 5% false-declaration target. Panel a reports false declarations under a true tie; panel b reports correct declarations at a +0.30 °C² effect in the matched generator only. Bars are 95% Wilson intervals over independent test paths.",
)
ASSETS = [HERE/"figures/Figure_4.svg",SOURCE/"figures/Figure_2.pdf",
          HERE/"Figure_R2_Mediterranean.svg",HERE/"Figure_R4_Risk.svg"]
md = (HERE / "MANUSCRIPT_R4.md").read_text()
assert re.findall(r"^!\[Figure (\d+)", md, re.M) == ["1", "2", "3", "4"]
md = re.sub(r"^!\[Figure .*?\]\(.*?\)\s*\n", "", md, flags=re.M)
# Make links work when the compiled document leaves the repository.
pinned = "https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/2daa499ac1ffd4dfd43e5c8dc0f9322bd9012ec4/reproducibility/phase_06_editorial/"
md = re.sub(r"\]\(((?:REVIEW_R[23]|R4_DISPLAY_ITEMS)\.md)\)",lambda m:"]("+pinned+m[1]+")",md)
with TemporaryDirectory(prefix="sst_phase6_r5_") as name:
    work = Path(name)
    (work/"body.md").write_text(md)
    def run(*cmd):
        subprocess.run(cmd, check=True, cwd=work)
    run("pandoc","body.md","-o","body.docx")
    run("soffice",f"-env:UserInstallation=file://{work}/office","--headless","--convert-to","pdf","body.docx")
    appendix = []
    with fitz.open(work/"body.pdf") as body, fitz.open() as out:
        out.insert_pdf(body)
        for i,(asset,caption) in enumerate(zip(ASSETS,CAPTIONS),1):
            if asset.suffix==".svg":
                drawing=work/f"plate{i}.pdf"
                run('inkscape',str(asset),f'--export-filename={drawing}')
            else:
                drawing=asset
            with fitz.open(drawing) as plate:
                page=out.new_page(width=612,height=792)
                page.insert_text((47,49),f"Figure {i}",fontsize=15)
                src=plate[0].rect
                width=min(183*72/25.4,530*src.width/src.height)
                height=width*src.height/src.width
                page.show_pdf_page(fitz.Rect((612-width)/2,66,(612+width)/2,66+height),plate,0)
                spare,scale=page.insert_htmlbox(fitz.Rect(47,78+height,565,716),escape(caption),
                         css="body{font-family:serif;font-size:10pt;line-height:1.28;}")
                assert spare>=0 and scale==1
                png=work/f"plate{i}.png"
                plate[0].get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(png)
                appendix += [f"### Figure {i}\n", f"![]({png}){{width=6.9in}}\n", caption+"\n"]
        out.set_metadata({"title":"When can surface observations identify the better ocean forecast?",
                          "subject":"Phase 6 editorial manuscript · R5 render of R4 evidence"})
        out.save(OUT/"Phase6_Editorial_R5.pdf",garbage=4,deflate=True)
    (work/"word.md").write_text(md+"\n\n## Main figures\n\n"+"\n".join(appendix))
    run("pandoc","word.md","-o",str(OUT/"Phase6_Editorial_R5.docx"))
