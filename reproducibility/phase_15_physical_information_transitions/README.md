# Phase 15 | Physical limits to identifying the better ocean forecast

[中文结论与投稿判断](EXECUTIVE_SUMMARY_CN.md) · [Article](main.pdf) · [Supplement](supplement.pdf) · [Research report](RESEARCH_REPORT.md) · [Figures](figures) · [Responses](reviews/RESPONSE.md)

The main result gives an exact price for each of two single-purchase experiments and an example where recovery reversals survive but price reversals disappear. A separate repeated Gaussian experiment has a certified cost ratio below 1.277. Another menu has an exact adaptive advantage with independent instruments. No measured Yellow Sea reversal is claimed.

## Evidence map

| Question | Proof and limitations | Implementation and data |
|---|---|---|
| Physical ambiguity, package prices and saturation | [Supplement source](supplement.tex), [support audit](physics.md) | [Formula](transitions.py), [raw-record implementation and tests](package_test.py), [curves](transitions.csv), regions.npz |
| Original continuous experiment | [Directed enclosures and correction ledger](bounds.md) | [Integer certificate](bounds.py), [backward recursion](check_bounds.py), [two-sided diagnostic](integrity_check.py) |
| Independent instrument errors | [Product parameter set](adaptive.md) | [Rational LP verification](routing.py), [table](routing.csv) |
| Physical applicability | [Profile proofs and provenance](physics.md) | [Profiles](physical.py), [density](density.py), physical.csv, rawargo.csv, density.csv |
| External evidence and prices | [Protocol and planning](FIELD.md) | [Calculations](field_check.py), field_prices.csv |
| Priority and verification | [Literature](LITERATURE.md), [bibliography](references.bib), [integrity](INTEGRITY.md) | [Run log](checks.txt), [render audit](qa.txt), [figure source](figures.py) |

## Reproduction

Use a fresh checkout of this repository. Historical input paths are relative to this directory. Check the snapshot before regenerating PDFs. A rerun replaces outputs in this phase only. Use Python 3.12, system TeX Live with pdfLaTeX, BibTeX and XeLaTeX, DejaVu Sans, Poppler and Bash. The optional repository skill installer at the root is required to repeat the pinned visual audit. It was run for this release. From this directory run

~~~bash
sha256sum -c SHA256SUMS
python -m venv /tmp/phase15-repro
source /tmp/phase15-repro/bin/activate
python -m pip install -r environment.lock
./reproduce.sh
~~~

The runner checks 31 historical inputs, compares five regenerated CSVs byte for byte to the local release, verifies inequalities and rebuilds graphics and manuscripts. The cost proof uses integers and rational arithmetic. Floating diagnostics, GSW and graphics are environment dependent. Rendering timestamps, font subsets, generated SVG identifiers and PDF hashes may change. Do not assess mathematical agreement by hashing regenerated PDFs. No live price access is needed. The audit tools are in the repository's ignored .agents tree after running the phase 8 installer. Run from the repository root if needed

~~~bash
python reproducibility/phase_08_nature_skills/scripts/install_skills.py
~~~

The locked Nature Skills source is 53cecc0d65c9a0113bd34e00e1e0567c8c38f60e. The installer verified 25 directories. Workflows used were Python figure preparation, scientific writing, reviewer simulation, citation scope and data availability. No generative ocean imagery. The visual checks are automated plus screen review, without a printer proof or independent accessibility certification.
