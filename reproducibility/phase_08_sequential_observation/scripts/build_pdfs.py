"""Build the six-plate manuscript, mathematical supplement and companion atlas."""
import argparse
import importlib.util
from pathlib import Path
import re
import subprocess

import pymupdf

PHASE=Path(__file__).resolve().parents[1]
QA=PHASE.parent/"phase_08a_nature_figure"
P7=PHASE.parent/"phase_07_robust_identifiability"
R=importlib.util.spec_from_file_location("paper_renderer",P7/"scripts/build_pdfs.py")
renderer=importlib.util.module_from_spec(R)
R.loader.exec_module(renderer)
renderer.PHASE=PHASE


def caps(path):
    content=re.split(r"^## ((?:Figure|Extended_Data)_[A-E1-6])\s*$",path.read_text(),flags=re.M)
    return {content[i]:re.split(r"^# ",content[i+1],maxsplit=1,flags=re.M)[0].strip()
            for i in range(1,len(content),2)}


def place(path,label,text):
    latex=subprocess.run(["pandoc","--from=markdown+tex_math_single_backslash","--to=latex"],
                         input=text,text=True,capture_output=True,check=True).stdout.strip()
    assert len(text.split())<250
    return ("\n\\noindent\\begin{minipage}{\\linewidth}\n"
            "\\makebox[\\linewidth][c]{\\includegraphics[width=183mm]{\\detokenize{"
            +str(path)+"}}}\\par\\smallskip\n{\\small\\textbf{"+label+".} "+
            latex+"}\n\\end{minipage}\\par\\medskip\n")


def run(scratch):
    scratch.mkdir(parents=True,exist_ok=True)
    captions=caps(QA/"CAPTIONS.md")
    article=(PHASE/"MANUSCRIPT.md").read_text()
    article=re.sub(r"^!\[.*?\]\(../phase_08a_nature_figure/figures/(Figure_[1-6])\.png\)$",
        lambda z:place(QA/"figures"/f"{z[1]}.pdf","Figure "+z[1][-1],captions[z[1]]),article,flags=re.M)
    renderer.render(article,scratch,PHASE/"MANUSCRIPT.pdf")
    theory=scratch/"THEORY_RENDER.pdf"
    renderer.render((PHASE/"THEORY.md").read_text(),scratch,theory)
    combined=pymupdf.open()
    for path in (theory,P7/"SUPPLEMENT.pdf"):
        with pymupdf.open(path) as doc:
            combined.insert_pdf(doc)
    combined.set_metadata({"title":"Sequential ocean forecast identifiability — mathematical supplement"})
    combined.save(PHASE/"MATHEMATICAL_SUPPLEMENT.pdf",garbage=4,deflate=True)
    combined.close()
    old=caps(PHASE.parent/"phase_08_nature_skills/CAPTIONS.md")
    blocks=[]
    for path in sorted((QA/"extended").glob("*.pdf")):
        _,i,name=path.stem.split("_",2)
        blocks.append(place(path,f"Extended Data Figure {int(i)}",old[name]))
    assert len(blocks)==17
    renderer.render("\n\\clearpage\n".join(blocks),scratch,QA/"EXTENDED_DATA_ATLAS.pdf")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scratch",type=Path,required=True)
    run(cli.parse_args().scratch.resolve())
