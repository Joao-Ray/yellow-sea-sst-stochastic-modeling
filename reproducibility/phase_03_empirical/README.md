# 黄渤海 SST 预测排名的统计稳定性

[六页中文总报告](FINAL_EMPIRICAL_REPORT.pdf) · [English results draft](ENGLISH_RESULTS_DRAFT.md) · [复算入口](REPRODUCIBILITY_REPORT.md) · [八轮内部自审](EMPIRICAL_REVIEW_LOG.md)

**结论**　开发期条件下，主要模型对的 30 日夜间 MSE 差为 +0.0179°C²，区间跨零。季节对比及特定误差预算下的区间缩减得到支持。平台留出否决了直接外推的代理预算。现有材料不足以确定潜在真实排名。

|问题|研究记录|
|---|---|
|证据来源|[前期遗留](PHASE_01_02_FOLLOWUP.md) · [资料审计](DATA_SOURCE_AUDIT.md) · [清单](DATA_MANIFEST.csv)|
|统计问题|[假设](configs/HYPOTHESES.md) · [直接推断](DIRECT_INFERENCE.md) · [配对结果](DIRECT_MODEL_COMPARISON.csv)|
|部分识别|[标定与阈值](ERROR_BUDGET_REPORT.md) · [624 个情景](PARTIAL_IDENTIFICATION_RESULTS.csv) · [三源](logs/three.csv)|
|时间与季节|[延迟](DELAY_SENSITIVITY_RESULTS.csv) · [逐月](MONTHLY_RANKING_RESULTS.csv) · [极端与校准](EXTREME_EVENT_REPORT.md)|
|空间与采样|[环境分区](ENVIRONMENTAL_ZONING_REPORT.md) · [空间交叉验证](SPATIAL_COVARIANCE_REPORT.md) · [缺测](MISSINGNESS_ANALYSIS.md)|
|图表|[19 组图](figures/) · [图注及数据索引](figures/captions.csv) · [输入表](logs/)|
|待验证|[前瞻设计](PROSPECTIVE_PROTOCOL.json) · [摘要](PROSPECTIVE_PROTOCOL.sha256) · [功效](STATISTICAL_POWER_REPORT.md) · [第四阶段](PHASE_04_PLAN.md)|
