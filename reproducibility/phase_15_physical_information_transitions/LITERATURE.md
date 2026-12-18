# 文献与原创性审计

检索采用英文概念词和题名，跨学科，不限年份。执行环境日期为 2026-12-18 UTC。Crossref 的 query.title 每次取前三条，限流后逐次重试，另据历史审计追溯原文。OpenAlex 返回 429，未用作证据。候选数量有限，非系统综述。未完成全部期刊勘误检索。下表的键对应 [BibTeX](references.bib) 中全作者、题名、年份与 DOI。年份按 Crossref published 字段，可能早于印刷年份。NV 按登记记录保留作者名字拼法。DBV 采用正式出版作者次序，预印本次序不同。精读范围列到具体节，未把摘要核查当作证明复核。前序比较见 Phase 11 NOVELTY、Phase 13 LITERATURE 和 Phase 14 AUDIT。

## 数学候选与直接推论检验

|候选与最接近来源|既有条件及证据|本次条件、推论边界与原创性风险|
|---|---|---|
|S001 固定高斯实验的最近点分类。GJN 2015，10.1214/15-EJS1054|[原文 §2.3.1 式 7 及其后](https://arxiv.org/pdf/1311.6765) 给出已知非退化共同协方差、两不相交凸紧均值集的白化最近点与精确错误和。强支撑。|标准化距离 d 给出对称最坏错误 Φ(−d/2)，因最近点对提供下界且中垂面同时达到。直接应用，原创性风险高。若两类为单点、每类正确率至少 π，允许在观察前随机跳过，购买概率 q 满足 π≤(1−q)/2+qΦ(d/2)，无数据公平猜测可取等。反解即简单推论。若另有平局约束则须重做。|
|S002 单次预付套餐的确切价格与逆转。见 supplement.tex 的 Finite-risk price theorem。EF 2021，10.1137/20M1328476 与 GJN|[EF 定理 4 式 43、44](https://arxiv.org/pdf/2004.00192) 对标量线性泛函、子空间可逼近集与范数球误差求线性恢复权重。GJN 用高斯观测。二者是部分支撑。|共同均匀残差在辅助量上完全消失，最大纤维两端在同一辅助量达到，平局和分离赢家给出平移均匀律。以两分布总变差 v 限制购前猜测与购后额外功效，同时约束两方向平局风险，最低购买概率为 max{(π−α)/v,(2π−α)/(1+v)}，超过 1 则不可行。另需正文的间隔与概率条件。EF 与 GJN 均不直接给出这个联合消元与同时可达性。风险中高，模型特定结果。总变差不等式和随机化属于经典工具。需进一步排查带拒判的稳健检验、平移族及付费试验设计。|
|S002b 两次逆转及失效。沿用 S002 文献及前期 Phase 14 THEORY §1|在同价、两套餐均可行且 v 严格位于 0 与 1 之间时，最优价格随半径严格增大。|两个严格逆转由单调性直接继承。v 同时饱和时购价打平，连同半径逆转构成条件缺失的反例。此步是简单推论，风险高。不能推广到可混合套餐的控制或独立重复。未知率零噪声边界修正见 physics.md。|
|S003 原始重复菜单下的成本上界，见 bounds.md。NV 2015，10.1080/07474946.2014.961864 与 DBV 2021，10.1080/07474946.2021.1912525|[NV §2 及定理 5.1](https://arxiv.org/pdf/1310.1844) 限有限观测与控制、受控马尔可夫转移，最优性为渐近。[DBV 摘要及模型](https://arxiv.org/pdf/1910.12697) 用各控制的单参数指数族。部分支撑。|三次普通观测的均值保留共同随机截距方差，随后改用抵消截距的联合差。双边错误、拒判、有限截断和方向取整产生具体可验证上界。上述渐近结论不给出该数字。模型特定证书，风险中，递推本身风险高。仍缺匹配的全策略下界。|
|S004 独立偏差下的严格成本差，见 adaptive.md。NAV 2013，10.1109/TAC.2013.2261188|[原文 §V 表 1 与式 23 起](https://arxiv.org/pdf/1205.0858) 三个位置、二元通道，控制决定哪个位置更易分辨，固定样本误差指数可严格改善。强支撑既有机制。|交换率先导决定哪个初始层关系到最终标签。有限次购买、平局、随机预排及提前停止下的最坏期望价格差无法直接从指数推出。路由原理已有，物理嵌入与特定价格差属模型特定命题，风险中高。先导区间重叠、连续状态和非恒定交换仍待研究。|

## 检索范围与证据强度

- 物理与贝叶斯设计检索 Bayesian inverse problems governed by PDEs。AA 2021 [综述摘要](https://arxiv.org/abs/2005.12998) 以减少参数不确定性安排测点。相关设计检索 geometric characterization correlated observations。HDP 摘要研究个体内相关、个体间独立的随机效应设计。另读 [Dette、Pepelyshev、Holland-Letz 2010](https://arxiv.org/pdf/1011.3333) 首页，DOI 10.1214/09-AOAS324。均仅背景支撑，方差目标不能认证有限错误概率。
- 检索 cost aware best arm identification。另核 [Kanarios、Zhang、Ying 2024, Cost Aware Best Arm Identification，定理 1](https://arxiv.org/pdf/2402.16710) 的 δ-PAC 价格下界。DOI 未确认，不与 Crossref 命中的其他作者同类论文合并。重复共同偏差使边际散度相加失效。
- 检索 Blackwell equivalent comparisons of experiments、Le Cam sufficiency and approximate sufficiency。Blackwell 1953 DOI 10.1214/aoms/1177729032 和 Le Cam 1964 DOI 10.1214/aoms/1177700372 仅核书目。出版页未返回可核 PDF。仅用直接构造的模拟核论证可比较性。若两个二元白化实验距离依次为 d₁≥d₂ 且 d₁>0，把第一个标准化观测乘 d₂/d₁，再加方差 1−(d₂/d₁)² 的独立正态即可生成第二个。不同参数映射、价格或菜单需另证。
- 检索 partial identification Manski、Smallwood optimal control partially observable、Sequential Design of Experiments Chernoff 与 Wald Wolfowitz optimum character。前两项沿用 Phase 13 审计中的 Manski 与 Smallwood–Sondik 摘要层比较。Chernoff 沿用 Phase 14。Wald 与 Wolfowitz 1948 DOI 10.1214/aoms/1177730197 仅核书目。未据此推断复合带平局问题的精确最优性。
- 检索 Ocean observing system simulation experiments。Gasparin 等 2019 [出版全文摘要与表 2](https://doi.org/10.3389/fmars.2019.00083) 以模拟真值抽样，在四套系统比较大西洋观测设计。HA 2016 摘要论及同化系统演进。二者仅背景支撑。本项目缺失独立真值及同化回放，不能宣称已完成对应 OSSE。
- 检索 Yellow Sea Cold Water Mass vertical mixing。Kim 等 2023 [出版摘要](https://doi.org/10.1007/s12601-022-00100-z) 在 2019 至 2022 年沿 35°N 追踪指示生物，温盐及生物分布支持两个站冬季混合，另一站提示浅水水团入侵。部分支撑季节机制，也警示平流。没有据此反演交换率或成本切换。
- 检索 value of information geophysical observation design 与 Ocean temperature sensor calibration systematic errors。返回钻井决策、摄影测量和海色传感器等条目，未找到可直接支持本仪器误差模型的证据。这里的检索深度不足以确认优先权。需另查温度计计量实验、校准漂移与海上部署采购资料。

当前无候选满足一般性原创理论的举证要求。可重复增量包括最大纤维与确切单次价格之间的联系、原基准的有限风险常数改善和在独立仪器误差下隔离先导信息价值。三者的参数空间不同，不能互作验证。
