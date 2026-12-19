# 黄渤海 SST Phase 23：两分钟导师讨论稿

[Phase 23 原合订 PDF](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/delivery/JOUC_Complete.pdf) · 目标期刊为 Journal of Ocean University of China；未投稿。这是区域可预报性稿，不替代另一条理论稿线。

![黄渤海季节记忆与逐年七天回报检验](PHASE23_MEMORY_SKILL.svg)

**一句话要点：冬季起始的区域平均异常相关衰减更慢，但记忆长不代表自回归能稳定胜过异常持续。**

- **a｜记忆是诊断量。** 去趋势的盆区均温异常相关首次低于或等于 1/e：冬季起始 79 天，夏季起始 23 天。按五年分块，冬夏差的区间为 13–88 天。不去趋势变成 103 和 63 天。起始季节不限制结束日期；不要把 79 天解释为异常持续期或可预报时限。来源：[滞后曲线](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/results/acf.csv)、[记忆表](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/results/memory.csv)。
- **b｜看基准和年份，不只报平均。** 七天 AR7 对异常持续的全年盆区 RMSE 增益定义为 100 × (1 − RMSE_AR7 / RMSE_AP)。图以零为基准，正值才是误差下降。2024 和 2025 分别为 −6.91% 和 −0.28%。图中没有逐年区间；不能把两年负值写成显著退步或体制转换。来源：[逐年配对 RMSE](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/results/paired.csv)；原稿 Fig. 5 是绝对误差图，两者不可互换。

| 描述性时段 | 日数 | 异常持续 RMSE | AR7 RMSE | 增益 |
| --- | ---: | ---: | ---: | ---: |
| 2016–2025 | 3,653 | 0.58579 °C | 0.55807 °C | +4.73% |
| 2016–2023 | 2,922 | 0.58367 °C | 0.54241 °C | +7.07% |
| 2024–2025 | 731 | 0.59422 °C | 0.61670 °C | −3.78% |

合并时以每年日数加权平方误差，再开平方，不对年度百分比求平均。全期复算与[已发布总表](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/results/skills.csv)一致。前后段分割在看过年度结果后完成，属于描述性检查；没有重拟合或新增留出检验。这里只用[修正训练边界后的结果](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/logs/boundary.md)，依然是事后定稿 OISST 的回报检验，不是实时验证。

**如何写原创性。** [Liu 等在 JGR: Oceans 的黄海论文](https://doi.org/10.1029/2025JC023264)已研究冬到冬的海表温度异常再现，不宜写“发现黄海海温记忆”。本稿的切口是每日尺度首次衰减、对去趋势和空间平均的敏感性，以及记忆是否能指导下一年短期预报。两者不在同一时间尺度，也不能从本稿相关曲线归因再现机制。

**下一步只做一件事。** 优先锁定同日、同格、可比观测目标的跨产品复核，在看结果前定下样本支持与主比较；用同一对已固定预测在两个产品上评分，交代产品共享输入。现有 AMSR2 和 iQuam 比较的时空支持不同，不能把差异归因于产品本身，也不算独立实证。先做这个，再决定是否扩写物理机制。

### 跨产品复核：可用样本预筛

先只看支持，不看共同样本得分。按原稿 30 天比较（AMSR2 降轨 vs iQuam 夜间），在 [逐日外部验证发布表](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/928d8c9b4854733c67e0d5ea213b2a9937eefff5/reproducibility/phase_23_sst_memory_predictability/results/external_daily.csv) 内取 AP 行的唯一日期，32 天与 123 天仅重合 **4 天**：2024-01-15、04-15、07-15、10-15。这是日期级上限，不是四个已匹配日期。逐日表已经聚合，没有格点、平台或过境时间，不能用两个日均误差恢复共同格误差。先冻结共同支持筛选，再扩充卫星日期或获取逐观测匹配表；在这以前只保留原来的产品内结果，不计算跨产品排名检验。
