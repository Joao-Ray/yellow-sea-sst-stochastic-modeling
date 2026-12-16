# Phase 1–5 综合证据审计

Phase 6 从远端 ba630a2 派生。该提交包含 Phase 5 的图源数组以及此前全部历史。逐件读取 588 个科研文件，路径、SHA-256 和结构指标见 [继承清单](logs/inherited_inventory.csv)。历史目录以 Git 比较保持一致。E1 为数学条件命题，E2 为已知真值模拟，E3 为可追溯回顾性结果，E4 为结果揭示前内部冻结的检验，E5 要求独立参考和实证确认。当前没有 E5。

|阶段|关键证据及复核|Phase 6 处置|
|---|---|---|
|1|[问题单](../phase_01_audit/ISSUE_TRACKER.csv)、[泄漏审计](../phase_01_audit/LEAKAGE_AUDIT_REPORT.md)、[统计审计](../phase_01_audit/STATISTICAL_AUDIT_REPORT.md)。原论文 PDF 与最终补充包缺件。历史 p 值对弱基准显著，对 EOF-AR 不显著。终版 OISST 标签与可得时间不等价|保留冻结参数与重训差异。用 46 天输入龄重建区间输入，限制为归档敏感性。原 PDF 和预报时间戳仍缺|
|2|[证明](../phase_02_theory/THEOREMS_AND_PROOFS.tex)、[可辨识性](../phase_02_theory/IDENTIFIABILITY_REPORT.md)、[创新评估](../phase_02_theory/NOVELTY_ASSESSMENT.md)及真实日损失|加上物理状态预算、行空间可辨识条件和观测位置定向方差下降，明确是已有数学的专门应用|
|3|[误差预算](../phase_03_empirical/ERROR_BUDGET_REPORT.md)、[缺测](../phase_03_empirical/MISSINGNESS_ANALYSIS.md)、[相关](../phase_03_empirical/SPATIAL_COVARIANCE_REPORT.md)、[功效](../phase_03_empirical/STATISTICAL_POWER_REPORT.md)。624 项中 78 矛盾、546 组保守外区间均跨零。混合核 71/72 触边|复算多个留出层上的预算迁移，量化依赖条件下的方差、错判和拒判权衡|
|4|[SHA 记录](../phase_04_validation/logs/archive.csv)、[原预测回放](../phase_04_validation/logs/replay.json)、[独立配对](../phase_04_validation/OBSERVATION_MATCHING_REPORT.md)、[物理机制](../phase_04_validation/PHYSICAL_MECHANISM_REPORT.md)、[极端事件](../phase_04_validation/EXTREME_EVENT_VALIDATION.md)|历史审计获得三个字节匹配对象，原预测增益 0.26165%，D=0.01975°C²。本轮复核继承的摘要及记录，新增实证使用 Phase 3 重训或固定模型再训练。本环境未复取锁定对象|
|5|[稿件](../phase_05_manuscript/MANUSCRIPT.md)、[九图数据](../phase_05_manuscript/source_data/README.md)、[矩阵](../phase_05_manuscript/EVIDENCE_MATRIX.csv)、[原创性](../phase_05_manuscript/ORIGINALITY.md)、[科学审计](../phase_05_manuscript/SCIENTIFIC_AUDIT.md)、[Nature 差距](../phase_05_manuscript/NATURE_GAP.md)|保留误差上限冲突、冷事件 81.31%→67.39% 和高错误率。新算两个地理小域、30 年气候基准、热收支代理及观测设计|

主要证据对象是配对平方损失差及其方向，完整域和条件支持的目标不同。永久不可见区域保留原掩膜。历史预测的匹配记录无法提供业务实时可得性的证据。具体阻碍见 [追踪表](FATAL_ISSUES_TRACKER.csv)。
