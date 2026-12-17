"""Typeset the English article, vector figure legends and supplementary note."""
import argparse
from pathlib import Path
import re
import subprocess

PHASE = Path(__file__).resolve().parents[1]

HEADER = r"""
\usepackage{graphicx}
\usepackage{caption}
\usepackage{float}
\usepackage{titlesec}
\titleformat*{\section}{\Large\bfseries}
\usepackage{microtype}
\captionsetup{font=small,labelfont=bf,labelsep=period,margin=0pt}
\setcounter{secnumdepth}{0}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt plus 1pt minus 1pt}
\setlength{\textfloatsep}{11pt plus 3pt minus 3pt}
\setlength{\intextsep}{10pt plus 3pt minus 3pt}
\setlength{\abovecaptionskip}{5pt}
\setlength{\belowcaptionskip}{0pt}
\renewcommand{\topfraction}{.88}
\renewcommand{\bottomfraction}{.82}
\renewcommand{\textfraction}{.10}
\renewcommand{\floatpagefraction}{.65}
\clubpenalty=10000
\widowpenalty=10000
\raggedbottom
"""


def to_tex(markdown):
    call = ["pandoc", "--from=markdown", "--to=latex"]
    return subprocess.run(call, input=markdown, check=True, text=True, capture_output=True).stdout.strip()


def plate(key, legend, figures, *, extended=False):
    number = key.rsplit("_", 1)[1]
    pdf = figures / (key + ".pdf")
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    image = r"\makebox[\linewidth][c]{\includegraphics[width=183mm]{\detokenize{" + str(pdf) + "}}}"
    text = to_tex(legend)
    if extended:
        return (
            "\\clearpage\n\\noindent " + image + "\\par\n"
            + r"\vspace{5pt}{\small \textbf{Extended Data Fig. " + number + ".} "
            + text + "}\n"
        )
    return (
        "\\begin{figure}[H]\n\\centering\n" + image
        + "\n\\caption{" + text + "}\n\\end{figure}\n"
    )


def render(source, target, scratch):
    md = scratch / f"{target.stem}.md"
    md.write_text(source)
    header = scratch / "article_header.tex"
    header.write_text(HEADER)
    fonts = [
        "-V", "mainfont=Liberation Serif", "-V", "sansfont=Liberation Sans",
        "-V", "mathfont=Latin Modern Math",
    ]
    cmd = [
        "pandoc", str(md), "--from=markdown+raw_tex", "--pdf-engine=xelatex",
        "--no-highlight", "-H", str(header), "--metadata=lang:en",
        "-V", "papersize=a4", "-V", "fontsize=11pt",
        "-V", "geometry:top=16mm,bottom=16mm,left=17mm,right=17mm",
        "-V", "colorlinks=true", "-V", "linkcolor=black", "-V", "urlcolor=blue",
        *fonts, "-o", str(target),
    ]
    subprocess.run(cmd, cwd=PHASE, check=True)


def build(figures, output, scratch):
    captions = re.split(r"^## (\w+)\s*$", (PHASE / "CAPTIONS.md").read_text(), flags=re.M)
    captions = {captions[i]: captions[i+1].strip() for i in range(1, len(captions), 2)}
    article = (PHASE / "MANUSCRIPT.md").read_text()
    article = re.sub(r"\{\{(Figure_\d+)\}\}",
                     lambda m: plate(m[1], captions[m[1]], figures), article)
    article += "\n" + "\n".join(plate(k, v, figures, extended=True)
                                    for k,v in captions.items() if k.startswith("Extended_Data_"))
    output.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    render(article, output / "MANUSCRIPT.pdf", scratch)
    supplement = (PHASE / "SUPPLEMENT.md").read_text()
    render(supplement, output / "SUPPLEMENT.pdf", scratch)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", type=Path, default=PHASE / "figures")
    parser.add_argument("--output", type=Path, default=PHASE)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    build(args.figures.resolve(), args.output.resolve(), args.scratch.resolve())
