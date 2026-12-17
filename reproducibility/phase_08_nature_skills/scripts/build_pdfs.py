"""Build the revised manuscript and current-scale atlas of the 12 inherited plates."""

import argparse
import importlib.util
from pathlib import Path
import re
import subprocess

PHASE = Path(__file__).resolve().parents[1]
RENDERER = PHASE.parent / "phase_07_robust_identifiability/scripts/build_pdfs.py"
spec = importlib.util.spec_from_file_location("phase7_pdf_tools", RENDERER)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)
renderer.PHASE = PHASE


def make_plate(name, captions):
    caption = subprocess.run(["pandoc", "--from=markdown+tex_math_single_backslash", "--to=latex"],
                             input=captions[name], text=True, capture_output=True, check=True).stdout.strip()
    path = PHASE / "figures" / f"{name}.pdf"
    label = ("Extended Data Figure " + name[-1]) if name.startswith("Extended") else f"Figure {name[-1]}"
    return ("\n\\noindent\\begin{minipage}{\\linewidth}\n"
            "\\makebox[\\linewidth][c]{\\includegraphics[width=183mm]{\\detokenize{"
            + str(path) + "}}}\\par\\smallskip\n"
            + "{\\small\\textbf{" + label + ".} " + caption + "}\n\\end{minipage}\\par\\medskip\n")


def build(scratch):
    scratch.mkdir(parents=True, exist_ok=True)
    blocks = re.split(r"^## ((?:Figure|Extended_Data)_[A-E1-6])\s*$",
                      (PHASE / "CAPTIONS.md").read_text(), flags=re.M)
    captions = {blocks[i]: re.split(r"^# ", blocks[i + 1], maxsplit=1, flags=re.M)[0].strip()
                for i in range(1, len(blocks), 2)}
    for name, caption in captions.items():
        if len(caption.split()) >= 250:
            raise ValueError(f"Legend reaches the 250-word limit: {name}")
    article = re.sub(r"^!\[.*\]\(figures/(Figure_[A-E])\.png\)$",
                     lambda match: make_plate(match[1], captions),
                     (PHASE / "MANUSCRIPT.md").read_text(), flags=re.M)
    renderer.render(article, scratch, PHASE / "MANUSCRIPT.pdf")
    atlas = "\n\\clearpage\n".join(
        make_plate(f"{prefix}_{i}", captions) for prefix in ["Figure", "Extended_Data"] for i in range(1, 7))
    renderer.render(atlas, scratch, PHASE / "COMPANION_FIGURE_ATLAS.pdf")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scratch", type=Path, required=True)
    build(cli.parse_args().scratch.resolve())
