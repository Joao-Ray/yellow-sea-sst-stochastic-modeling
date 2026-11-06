# 本轮交付与公开范围

日期：2026-11-06。请先读 [核查总报告](AUDIT_REPORT_zh.md)，再查看 [作者和领域老师清单](AUTHOR_REVIEW_zh.md)。本项目仍是待审阅研究稿；没有投稿、作者批准或一区录用承诺。

## 可直接审查的材料

- [来源、匹配和独立性](provenance/REPORT_zh.md)，[逐平台范围](provenance/platform_trace.csv)，[数据使用与再分发权限](provenance/data_permissions.csv)。有限上游记录重叠不等于确认最终OISST摄取。
- [数值报告](numerics/REPORT_zh.md)，[区域预设方案](numerics/protocol.json)，[空间预设方案](numerics/spatial_protocol.json)，[区域完整评分](numerics/scores.csv)，[空间完整评分](numerics/spatial_scores.csv)，[独立计算复核](INDEPENDENT_REVIEW.md)。所有预设比较和失败均保留。
- [逐模型复现矩阵](reproduction/reproduction_matrix.csv)，[可执行说明](reproduction/REPRODUCE.md)，[时间信息集与泄漏检查](reproduction/LEAKAGE_AND_AVAILABILITY.md)。回放、条件重训和从头复现分别验收。
- [英文正文](../../paper/submission/manuscript_en.md)、[补充材料](../../paper/submission/supplement_en.md)，[主张与证据](CLAIMS.md)，[逐项修改说明](REVISION_LOG.md)，[引用核查状态](LITERATURE_CHECK.md)。
- 本地/交付压缩包中的 [正文PDF](pdf/manuscript_en.pdf) 和 [补充PDF](pdf/supplement_en.pdf)：24页和34页；[视觉检查](pdf/VISUAL_REVIEW.md)、[版本校验](pdf/pdf_manifest.json)。PDF未复制到GitHub审阅分支，GitHub读者可看同版Markdown；下载到本地的完整交付包才含PDF。

## 两种材料范围

**本地完整审查证据**还保存逐预测对照、训练中间数组、原始来源探查片段、PDF逐页渲染及修订前源稿。本地三个专题checksum清单涵盖其完整范围。没有删除不利结果，也没有将新评分覆盖到原实验档案。

**可公开的源代码与审阅包**包括代码、明确版本依赖、配置、可运行核查脚本、研究稿及图表、完整聚合评分、所有区间、逐模型状态、来源及哈希记录；不打包第三方原数据、逐条匹配原观测、训练数组、拟合对象、凭据或环境缓存。极端日期表保留全部行、日期/区域/时长/位置与预测差值，省去原观测和预测数值列，分别见 [区域表](extreme_dates_public.csv)、[空间表](spatial_extreme_dates_public.csv)。这是固定列投影，不是按模型优势筛选结果。

`public_manifest.json`逐文件记录公开材料的SHA256，并列出本轮本地证据的排除文件及理由；`local_evidence_manifest.json`记录本轮本地证据，PDF逐页图仅用其专项审查记录追踪。完整逐树哈希、大型空间追踪、逐日聚合损失及逐文件保存记录一并放入ZIP，GitHub不重复这些大型文件；此项排除也逐一写入公开清单。所有486组聚合评分、792组区间和完整复现矩阵均公开。

这些清单的范围不同，不能把公开包中没有逐预测原始记录理解为“已经公开全部数据”。

交付压缩包位于项目相邻目录 `yellow-sea-audit-2026-11-06-source-review.zip`，另有SHA256及ZIP逐文件验收记录。它是**含审阅PDF的源代码/聚合证据包，不是完整实证数据包**。没有原始/冻结输入的读者可运行合成软件示例，但不能据此宣称复现全部论文实证。合法获取方法、版本、哈希和阶段输入在复现说明及来源表中给出。

## 权限与剩余事项

代码MIT许可证不替代数据提供方条款。RSS批量镜像权限、Marine Regions再分发条件及其他提供方的具体要求应单独确认；本轮未把这些原文件重新公开。无需数据权限的代码检查和本地核查已完成，数据授权、作者身份/排序/单位/贡献、经费、冲突、目标期刊及AI辅助声明仍需责任作者确认。

如要进一步主张实时预测，必须重建实际发行时刻的信息集并另行回测；如要主张统计独立验证，必须取得可核实的排除/使用信息或新观测。当前局部数值探查不提供全环境误差上界，重新估计预处理的9组差异仍保留为未解决事项。
