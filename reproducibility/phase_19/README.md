# Sequential identification under persistent measurement errors

[中文总结](EXECUTIVE_SUMMARY_CN.md) · [研究报告](RESEARCH_REPORT.md) · [Article PDF](manuscript/main.pdf) · [Mathematical supplement PDF](manuscript/supplement.pdf) · [Figures](figures/) · [Claim register](CLAIM_EVIDENCE_MATRIX.csv)

At a specified tie, joint residual correlation .005 makes the original probability of a wrong call **greater than 5.2358%**. A switch to fresh ordinary and calibration observations keeps global error **below 4.9856%** under the specified independent channel assumptions. This is a conditional mathematical guarantee. No claim of calibrated field performance or exact minimax optimality is made.

## Where to look

* [Model definitions and comparisons](MODEL_REGISTER.md), [all eight models](results/models.csv), [stopped cost bounds](results/envelope.csv) and [simulation points](results/paths.csv).
* [Streaming policies](experiments/policy.py), [fallback](experiments/control.py), [failure certificate](scripts/failure.py), [independent audit](tests/audit18.py) and [theory](theory/).
* [Instrument registry and data availability](calibration/README.md), [Argo and Copernicus audit](ocean_physics/README.md), [new validation design](validation/README.md) and [locked prior protocol](../phase_13_physics_sequential_validation/PROTOCOL.md).
* [Literature and priority audit](literature/ORIGINALITY_AUDIT.md), [internal simulated reviews](reviews/), [responses](reviews/RESPONSE.md) and [journal assessment](reviews/JOURNALS_CN.md).
* [Clean environment replay](results/replay.txt), [reproduction notes](REPRODUCIBILITY.md) and [release manifest](SHA256SUMS).

## Rebuild from a checkout

Use Python 3.12, a recent TeX Live installation with pdfLaTeX, BibTeX, microtype, caption and booktabs, and Poppler. Run from this directory. Keep the earlier phase directories in the checkout. Verify delivered hashes before rebuilding.

~~~bash
sha256sum -c SHA256SUMS
python3 -m venv /tmp/sst19
. /tmp/sst19/bin/activate
python -m pip install -r environment.lock
./reproduce.sh
~~~

The science-only option skips TeX. Network access to raw.githubusercontent.com is needed to replay the third-party calibration audit unless CTD_CACHE points at a directory containing the ten named files from [sources.csv](calibration/sources.csv). The build checks original byte hashes. Do not use optimized Python. This is a research branch derived from 59e4d2ac2c6743a2206b644433828b655bd7ef02. The independent 2027 evaluation is outside this release.
