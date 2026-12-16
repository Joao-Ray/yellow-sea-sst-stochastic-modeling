# 六轮内部审稿记录

以下为本次计算与写作中的自审，未引入外部审稿人。证据指向本目录或仓库根目录的实际文件。各轮按审查问题整理，部分测试在后续轮次重跑。

|轮次|发现与影响|已做修改和复核|未解决或否证条件|
|---|---|---|---|
|1 文献|2025 年 proxy reliability 已包括 Niño 3.4 SST。排名质量和同时名次集合已有对应方法|取消 RRP、RSI 和 OSI 三指标首创叙述。矩阵 31.5、60.0、61.1、59.0 和 logs/abstract_check.csv 保留对照|31.5 未取得全文，若已有等价共同预算规则则仅保留应用|
|2 定义|单日异号、整段换号与潜在错排有不同随机单位。用区域气候态增量投影保留起点异常，不能充当纯格点气候态|改为 2010–2019 三谐波格点气候态，重跑七模型联合排名。保留 Selected 和 RegionalAP 还原论文。logs/prepare.txt、pairs.csv、rank.csv|投影和平面模型的表示能力仍不同|
|3 证明|CS 上界无法判定反转。平局半径在投影重合、球包含、相切和预测相同时易误判|把球相容、达到平局与严格反转分开。补降维、凸对偶和一维退化情形。80 个随机四维问题以 SLSQP 核对，初用平方约束时线搜索退出，改为等价范数约束和显式梯度后全部重跑，最大误差 4.59×10⁻¹⁰ 以下。另用多中心对偶复核 18 组阈值，最大对偶间隙约 3.14×10⁻¹⁴|物理范围及不同响应算子会改变精确识别集|
|4 可识别性|未知误差共同项在产品差中抵消。差场 PSD 不等于真误差可估，预算太小会与数据冲突|加入任意排名反例、独立预算要求与四矩联合投影。logs/outer.csv 中 18 个冲突，270 个未决。未将冲突记为胜出|无排除同化且时深匹配的标定资料|
|5 数值与边界|相关系数 0.99999999 时，原条件积分漏掉窄过渡区，返回 0，解析值 0.0000450158。强依赖模拟暴露严重漏覆|自适应求积增加转折点和局部尺度，扩展正负极端相关回归测试。logs/check.txt、tests.txt、SIMULATION_VALIDATION.csv。正态与 t 的零均值角公式通过，57 行中 35 条检查和 22 条诊断分开报告|数值容差并非通用误差上界。短块区间不能用作有限样本保证|
|6 数据与可行性|约七成格点对缺同日观测，冬季核的留年误差大，分季拼接会制造虚假相邻日|单独按连续片段重采样，补留年留区诊断与方向分箱，保留每一格点对计数。检查 24 组排名的质量守恒及 18 组总体恒等式。参见 logs/seasonal.csv、support.csv、spatial_fit.csv 和 check.txt|短季节未解决长期依赖。未经新样本重复，无法承诺确认性结果|

## Review summary

The closest proxy-reliability paper already includes an SST application. The defensible question concerns the set of simultaneous RMS restrictions under which an ordering is forced. A nearly singular integration failure was corrected and added to regression tests. Strong dependence led to severe undercoverage in a deliberately small experiment. No latent winner survives the exploratory moment projection. A separate replication, independent calibration and a full comparison against the closest prior art remain necessary.
