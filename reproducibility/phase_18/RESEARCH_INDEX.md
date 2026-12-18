# Phase 18 导航

先读 EXECUTIVE_SUMMARY_CN.md 和 MANUSCRIPT.pdf。证明以 MATHEMATICAL_SUPPLEMENT.pdf 的 S1–S8 为准，历史条件见 comparator/PROTOCOL.md。

|问题|报告|复算入口|
|---|---|---|
|旧保证与失效|THEOREM_AND_PROOF_AUDIT.md|comparator、stress.py|
|共享平局约束|LOWER_BOUND_REPORT.md|lower.py、sensitivity.py|
|新候选及上界|数学补充 S2–S3|upper.py、verify18.py|
|饱和与协方差不确定性|INFORMATION_SATURATION_REPORT.md|数学补充 S4、S8|
|异价与交叉相关|OPTIMAL_CONTROL_REPORT.md|数学补充 S5|
|历史站对|MULTI_PLATFORM_VALIDATION_REPORT.md|field.py|
|物理预测|PHYSICAL_MECHANISM_REPORT.md|数学补充 S7|
|图件|FIGURE_AUDIT.md|figures.py、QA.py|
|局限与评审|ORIGINALITY_AUDIT.md、NATURE_REVIEW_REPORT.md|review/ 为修订前冻结包|
|重放|REPRODUCIBILITY_REPORT.md|run.sh|

禁止将 INVALID 文件中的旧结果用作支持数据。数据来自历史公开档案，访问路径见 DATA_MANIFEST.csv。CLAIM_EVIDENCE_MATRIX.csv 给出分级。
