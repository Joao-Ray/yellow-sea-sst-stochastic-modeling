# Phase 28　渤海春季海温记忆与七天持续性预报技巧

[中文审阅稿 PDF](Phase28_CN.pdf) · [Word](Phase28_CN.docx) · [正文源文件](manuscript.md) · [分析前记录](PROTOCOL.md) · [内部模拟审稿与修订](REVIEW.md) · [投稿核对表](SUBMISSION.md) · [投稿信草稿](cover_letter.md)

延续 [Phase 27](../phase_27_seasonal_physics/) 的 97df090。聚焦渤海99个格点，验证目标是七天持续性预报技巧在当年春季的空间百分位。误差单位为百分位的小数尺度，不是海温的摄氏度误差。2026年是回顾性留出，2016至2025年经过多次探索。稿件尚未提交。

**结论**　以回归拟合的历史技巧为基线，加入跨季记忆使十年合并误差下降0.79%。十年平均排序相关差为0.050，联合重采样范围为−0.124至0.234。2026年两种记忆模型均减小误差，但排序相关低于回归基线。事后补算的历史直接平均在两个时段的误差均最低。证据不足以推荐以记忆模型替代历史平均。

| 预测方法 | 十年合并RMSE | 十年平均秩相关 | 2026年RMSE | 2026年秩相关 |
| --- | ---: | ---: | ---: | ---: |
| H 历史回归 | 0.2883 | 0.241 | 0.2877 | 0.605 |
| T 加入跨季记忆 | 0.2861 | 0.291 | 0.2851 | 0.363 |
| I 加入季内记忆 | 0.2936 | −0.044 | 0.2757 | 0.390 |
| D 历史直接平均，事后对照 | 0.2833 | 0.241 | 0.2472 | 0.605 |

## 证据索引

| 内容 | 逐项核查 |
| --- | --- |
| 训练与预测 | [逐格年度秩](inputs.csv)、[回归系数](coefficients.csv)、[逐格预测](predictions.csv)、[表1](baseline.csv)、[近似并列秩](ties.csv) |
| [图1](Fig1.pdf)和[图2](Fig2.pdf) | [逐年误差及重采样](scores.csv)、[排序与重排](ranking.csv)、[误差分解](decomposition.csv)、[等配对数试验](equal_count.csv)、上阶段的[十年增益差](../phase_27_seasonal_physics/contrast.csv)和[排序差](../phase_27_seasonal_physics/ordering_blocks.csv) |
| [图3](Fig3.pdf) | [逐日强迫](daily.csv)、[月均场](monthly.csv)、[积分及温差](energy.csv)、[删年检验](energy_correlations.csv)、[共同覆盖](shared_grid.csv)、[混合层重复值](mld_check.csv)、上阶段的[空间](../phase_27_seasonal_physics/transition.csv)和[年际](../phase_27_seasonal_physics/transition_within.csv)结果 |
| [图4](Fig4.pdf) | [卫星有效样本](reference_coverage.csv)、[主门槛格点技巧](reference_cells.csv)、[三种参考资料与全部门槛](reference_scores.csv)、[ACSPO两个月](acspo_partial.csv)、[现场筛查](station_sources.csv) |

## 复算

从完整研究分支进入本目录，使用 Python 3.12、curl、LibreOffice、Liberation Serif、Noto Sans CJK 与 Noto Serif CJK。仅复核结果可执行以下三步。校验和针对发布原件，重绘、重新下载或另存文档后文件字节可能不同。

~~~bash
sha256sum -c SHA256SUMS
python -m pip install -r ../phase_27_seasonal_physics/requirements.txt
OPENBLAS_NUM_THREADS=1 python verify.py
~~~

全流程建议使用独立副本，脚本会重新生成同名表格和相邻阶段的中间文件。默认使用上阶段已归档的 spring_fields.npz。若要从日值重新生成，下载历史资料后在上阶段目录运行 spring.py。历史空间诊断与十年区间的重算步骤见[上阶段说明](../phase_27_seasonal_physics/README.md)。

~~~bash
export OPENBLAS_NUM_THREADS=1
python ../phase_26_sst_validation/source/get_sst.py /tmp/oisst28
(cd ../phase_27_seasonal_physics && python ocean.py /tmp/go28)
python holdout.py /tmp/p28
python ranking.py
python equal_count.py
python flux.py /tmp/p28
python energy.py /tmp/p28 /tmp/go28/ocean.npz
python diagnostics.py /tmp/go28/ocean.npz /tmp/p28/flux_nodes.csv
python sentinel.py /tmp/slstr28
python acquire.py /tmp/p28
python stations.py
python evaluate.py /tmp/p28 /tmp/slstr28
python figures.py
bash render.sh
python verify.py
~~~

仅复绘四图可从本目录的表格执行 figures.py。文档由 build.py 读取 manuscript.md 与四幅PNG生成。文内表1保留排版数值，verify.py 独立与 baseline.csv 比对。更换数据后应先重审文字、图表和各处数字。

## 输入与限制

- [历史OISST清单](../phase_26_sst_validation/source/DATA_MANIFEST.csv)和[2026年提取校验](oisst_source.csv)。全年容器可能更新，以1月1日至5月31日的151×99个小端单精度值为准。按[网格表](../phase_26_sst_validation/analysis/geography.csv)零起始行号标识格点。各年技巧秩和记忆秩均按（秩−0.5）/99−0.5转换。历史输入从1996年取至目标年减二，记忆使用1982年至目标年前一年各春季结束日。以2001至2014年合并拟合，不用验证季更新系数。
- [预设方案](PROTOCOL.md)先于新增评分归档。2026年按13个空间块配对重采样5 000次，种子2801。十年差值沿用上阶段种子2712，兼用两年循环时间块。重排、误差分解、D、并列值、共同覆盖和等样本量均为补充分析。等样本量试验在记忆估计中从1983年开始，保留90日上限，随机种子2809。所有范围均以既有资料和模型为条件。
- [NCEP/NCAR逐日六分量](flux_sources.csv)、[掩膜](mask_source.txt)、[节点权重](nodes.csv)与[GLORYS12来源](../phase_27_seasonal_physics/ocean_sources.json)。日通量以W/m²计，累计乘0.0864得MJ/m²。62个格点对应海洋节点，其中59个对应同一节点。共同覆盖检验用58、2、1个格点加权。GLORYS12的mlotst编码集中，撤去基于混合层厚度的机制推论。
- [ODYSSEA资料](https://doi.org/10.48670/mds-00329)及[分块校验](slstr_sources.json)。18个变量分块返回403，保留缺测。multi为合成产品，slstr限来源标识16和17。2016年未取得符合筛选的SLSTR格点日，覆盖表中该产品从2017年开始。低于10点不作排序。external为卫星验证，matched为同格同日OISST，skill为同格完整春季OISST。三者均使用相同的起报与背景。主标准至少5个原生像元、30个有效日、三个月均有记录。1和3像元为事后宽松检验。
- [ACSPO来源](sat_sources.csv)仅有2026年4至5月，3月请求整月、分段和抽日均未取得可用文件，故未做整季评分。[NOAA产品说明](https://www.ncei.noaa.gov/products/optimum-interpolation-sst)记录自2021年10月起使用ACSPO输入。现场资料采用上阶段 observations.py 的筛查，2023至2026年12份春季文件均已读取。渤海通过筛查的记录为零，故 in_situ.csv 仅有表头。不能据此断言渤海不存在现场观测。
- 原始场、逐日卫星文件及站点原始数据未再分发。远端资料会更新，复算前比对清单并单独记录变更。ODYSSEA来源致谢如下。

These data were obtained from Copernicus Marine Service and produced by the Centre de Recherche et d’Exploitation Satellitaire (CERSAT), at Ifremer, Plouzané (France).
