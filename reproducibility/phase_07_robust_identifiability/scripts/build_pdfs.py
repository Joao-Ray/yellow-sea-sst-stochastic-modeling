"""Typeset Phase 7 paper and append the canonical TeX proofs to the supplement."""
import argparse
from pathlib import Path
import re
import subprocess

import fitz

PHASE=Path(__file__).resolve().parents[1]


def render(source, scratch, dest):
    md=scratch/f"{dest.stem}.md"
    md.write_text(source)
    subprocess.run(["pandoc",str(md),"--from=markdown+raw_tex+tex_math_single_backslash",
                    "--pdf-engine=xelatex","--no-highlight","--metadata=lang:en",
                    "-V","graphics=true","-V","papersize=a4","-V","geometry:margin=17mm","-V","fontsize=11pt",
                    "-V","mainfont=Liberation Serif","-V","mathfont=Latin Modern Math",
                    "-V","colorlinks=true","-o",str(dest)],cwd=PHASE,check=True)


def build(scratch):
    scratch.mkdir(parents=True,exist_ok=True)
    caps=re.split(r"^## (Figure_[A-E])\s*$",(PHASE/"CAPTIONS.md").read_text(),flags=re.M)
    captions={caps[i]:caps[i+1].strip() for i in range(1,len(caps),2)}

    def figure(match):
        name=match[1]
        caption=subprocess.run(["pandoc","--from=markdown+tex_math_single_backslash","--to=latex"],
                               input=captions[name],text=True,capture_output=True,check=True).stdout.strip()
        path=PHASE/"figures"/f"{name}.pdf"
        return ("\\par\\medskip\n\\noindent\\makebox[\\linewidth][c]{\\includegraphics[width=183mm]"
                "{\\detokenize{"+str(path)+"}}}\\par\\smallskip\n"
                "{\\small\\textbf{Figure "+name[-1]+".} "+caption+"}\\par\\medskip")

    article=re.sub(r"^!\[.*\]\(figures/(Figure_[A-E])\.png\)$",figure,
                   (PHASE/"MANUSCRIPT.md").read_text(),flags=re.M)
    # Keep each plate and its caption together at its first narrative callout.
    article=article.replace("\\par\\medskip\n\\noindent\\makebox", "\\par\\medskip\n\\noindent\\begin{minipage}{\\linewidth}\\makebox")
    article=article.replace("}\\par\\medskip","}\\end{minipage}\\par\\medskip")
    article=article.replace("\n## Data availability and references", "\n\\clearpage\n\n## Data availability and references")
    render(article,scratch,PHASE/"MANUSCRIPT.pdf")
    note=scratch/"SUPPLEMENT_NOTE.pdf"
    render((PHASE/"SUPPLEMENT.md").read_text(),scratch,note)
    doc=fitz.open()
    with fitz.open(note) as d:
        doc.insert_pdf(d)
    for name in ["ROBUST_IDENTIFIABILITY_THEORY","JOINT_DISTRIBUTION_SHIFT_THEORY"]:
        subprocess.run(["xelatex","-interaction=nonstopmode","-halt-on-error",
                        f"-output-directory={scratch}",str(PHASE/f"{name}.tex")],
                       cwd=PHASE,stdout=subprocess.DEVNULL,check=True)
        with fitz.open(scratch/f"{name}.pdf") as d:
            doc.insert_pdf(d)
    doc.set_metadata({"title":"Phase 7 supplementary information and mathematical proofs"})
    doc.save(PHASE/"SUPPLEMENT.pdf",garbage=4,deflate=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scratch",type=Path,required=True)
    build(cli.parse_args().scratch.resolve())
