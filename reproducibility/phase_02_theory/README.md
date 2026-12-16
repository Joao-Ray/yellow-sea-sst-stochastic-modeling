# Statistical Stability of Sea Surface Temperature Forecast Rankings under Observational Uncertainty

[中文总报告](FINAL_THEORY_REPORT.pdf) · [English mathematics and proofs](MATHEMATICAL_FRAMEWORK.pdf) · [六轮自审](THEORY_REVIEW_LOG.md) · [Phase 3](PHASE_03_PLAN.md)

**Decision.** The 2026 matched 30-day empirical reversal is reproducible. The latent ordering remains undetermined. The 2023–25 nighttime seven-day Tree versus EOF comparison also changes sign across products. These are retrospective, previously viewed samples. Conditional geometry and a conservative inferential extension are candidates for further evaluation. No claim of priority or operational performance is made.

|问题|证据|
|---|---|
|与前人工作的差距|[文献审查](LITERATURE_REVIEW.md) · [矩阵](LITERATURE_MATRIX.csv) · [候选贡献](NOVELTY_ASSESSMENT.md)|
|什么可以推断|[可识别性](IDENTIFIABILITY_REPORT.md) · [统计估计](STATISTICAL_ESTIMATION.md) · [证明源码](THEOREMS_AND_PROOFS.tex)|
|结果和失效案例|[真实试验](EMPIRICAL_PILOT_REPORT.md) · [模拟](SIMULATION_VALIDATION.csv) · [测试](logs/tests.txt)|
|重复计算|[日志与汇总数据](logs/) · [脚本](scripts/) · [数理模块](../../src/statistics/) · [测试程序](../../tests/statistics/)|

## 运行

从仓库根目录启动。用独立环境安装 logs/requirements.txt 和系统的 pdflatex、Noto Sans CJK SC。英文 PDF 需常规 TeX Live 数学和排版宏包。以下命令在副本上运行，重建派生表将替换副本中同名文件。离线步骤不需要下载原始观测。

```bash
export PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1
python -m pytest -v tests
cd reproducibility/phase_02_theory
python scripts/simulate.py
python scripts/pilot.py
python scripts/seasons.py
python scripts/certificate.py
python scripts/figures.py
python scripts/check.py
python scripts/report.py
pdflatex -halt-on-error MATHEMATICAL_FRAMEWORK.tex
pdflatex -halt-on-error MATHEMATICAL_FRAMEWORK.tex
```

要从原始场重建，在运行 pilot.py 前依照 Phase 1 的 REPRODUCIBILITY_REPORT.md 完成官方数据获取和计算至 external.py。使用自行生成的可信缓存及历史工作树，设置 H=/tmp/h 后运行 python scripts/prepare.py 和 python scripts/spatial.py。前者校验 1,339 份 RSS 子集和 12,024 个模型日损失，重建 daily.csv 与临时逐格场。后者只用逐格场，不上传受限数据。原作者树模型及完整发行版资料未随仓库提供。源图和原始数据受各自许可限制。

文献元数据可按 scripts/search.py、focused.py、abstracts.py 的查询更新。按日期保存新结果，不能假设检索名次不变。scripts/literature.py 用本次固定结果与人工审查注释生成矩阵，只有检查 DOI 对应关系后才可使用新检索。日志 fulltext.csv 的原文仅用于阅读，不在仓库分发。

## 文件解释

daily 中 O、A、F 前缀分别对应匹配 OISST、夜间 AMSR2 和全域 OISST 的日 MSE。缺测日的共同权重记 0。pairs 中 n 为有效日数，group 的 low/high 以 0.35 分，DJF 对 2026 仅含 1–2 月。matrix 和 joint 按 a 为候选、b 为对照，差值为 b 减 a。matrix 只存对称异号矩阵的上三角，反向差值取负。rank 中 r1–r7 为重抽名次质量。outer 的 A/B 指候选/对照，非产品。spatial_fit 的 year 指西部 2025，east 指东部 2023–24。模拟 CSV 的 DESCRIPTIVE 行只记录实算偏差，tolerance 不用于判定。seasons.py 的期段种子按固定顺序从 260218 生成。各模块提供函数说明及最小示例，tests/statistics 内有可执行边界用例。
