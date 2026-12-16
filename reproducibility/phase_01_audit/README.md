# 黄渤海 SST 复现审计

[中文审计报告](FINAL_AUDIT_REPORT.pdf) · [审稿问题](ISSUE_TRACKER.csv) · [下一阶段](PHASE_02_PLAN.md)

审计对象为 2026 年 12 月 16 日版的 28 页提取文本。计算使用历史实验分支、官方重取的数据及独立实现。原稿 PDF 与锁定预测文件缺失，无法认证原图版式及历史模型字节。本文各项结果只适用于所列回顾性设置。

|查阅目的|入口|
|---|---|
|版本、重复项、哈希|[资产清单](ASSET_INVENTORY.csv) · [冻结映射](logs/checksums.csv)|
|数据来源、有效覆盖和观测依赖|[清单](DATA_MANIFEST.csv) · [审计](DATA_AUDIT_REPORT.md) · [下载日志](logs/downloads.jsonl)|
|逐项核查|[结论证据](CLAIM_EVIDENCE_MATRIX.csv) · [原文索引](logs/manuscript_index.csv) · [图表溯源](FIGURE_AUDIT.csv)|
|起报时间与统计推断|[信息泄漏](LEAKAGE_AUDIT_REPORT.md) · [统计审计](STATISTICAL_AUDIT_REPORT.md) · [推断差值](logs/inference_comparison.csv)|
|执行与验证|[复算说明](REPRODUCIBILITY_REPORT.md) · [测试记录](logs/test_combined.txt) · [汇总日损失](logs/night_mse.csv)|

在本目录用 `python -m pytest -q scripts/test_offline.py` 可离线核对三年夜间 AMSR2 的检验和区间。完整重建需另取历史代码和官方数据。figures 中的旧版重绘与新作诊断图均不替代作者十二月原图。
