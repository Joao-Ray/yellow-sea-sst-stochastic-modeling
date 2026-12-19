# 黄渤海海温记忆与七天持续性预报技巧的季节差异

[中文审阅稿 PDF](Phase27_CN.pdf) · [Word](Phase27_CN.docx) · [正文源文件](manuscript.md) · [分析前记录](PROTOCOL.md) · [内部复核](REVIEW.md)

从 [Phase 26](../phase_26_sst_validation/) 的 6359544 延续。全部检验属于回顾性分析。固定历史基线下，渤海春季允许跨季配对时，加入记忆的技巧百分位预测误差降幅为 +0.79%。仅改用春季内部配对估计记忆后，降幅为 −1.83%。两种增益差的联合重采样范围包含零。空间关联不能证明层化的因果作用。并未投稿。

| 研究问题 | 表格与图件 |
| --- | --- |
| 年度复现与季节回报 | [汇总](summary.csv) · [逐年](by_year.csv) · [系数](fits.csv) · [截止日期](audit.csv) · [图1](Fig1.pdf) |
| 春季记忆定义 | [交叉试验](spring.csv) · [配对差值](contrast.csv) · [等数量试验](match.csv) · [逐年排序](ordering.csv) · [区间](ordering_blocks.csv) · [图2](Fig2.pdf) |
| 物理解释 | [春季偏相关](transition.csv) · [年际偏差](transition_within.csv) · [春季地图数据](spring_map.csv) · [图3](FigSpring.pdf) · [夏季图4](Fig3.pdf) |
| 海洋与大气诊断 | [覆盖](coverage.csv) · [控制地理差异](physics.csv) · [逐年](physical_years.csv) · [低温阈值](cold.csv) |
| 观测对照 | [渤海春季](spring_satellite.csv) · [三年抽样](external_ranks.csv) · [共同格点](external_errors.csv) · [站点](station.csv) |

## 复现

在本研究分支的当前目录运行。使用 Python 3.12、curl 及 requirements.txt 所列包。出图使用 Noto Sans CJK，文档另需 Noto Serif CJK、Liberation Serif 和 LibreOffice。运行前另存一份归档结果以便比较。代码依赖同分支中保留的 Phase 16 和 Phase 26 文件。请勿仅下载这个子目录运行。

```bash
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
python ../phase_26_sst_validation/source/get_sst.py /tmp/oisst27
python seasonal.py
python spring.py
python match.py
python ocean.py /tmp/glorys27
python atmosphere.py
python diagnose.py /tmp/glorys27/ocean.npz
python contrast.py
python transition.py /tmp/glorys27/ocean.npz
python observations.py
python check_external.py
python satellite.py
python figures.py
bash render.sh
python verify.py
```

仅查看春季渤海卫星对照时，下载 OISST 后可使用归档的 spring_fields.npz 和 spring_obs.csv 运行 satellite.py。加入 --download 会重新访问 93 份卫星文件。仅绘图时使用 summary.csv、winter_link.csv、spring.csv、spring_map.csv、Phase 26 的 geography.csv 及归档的 summer_map.csv。原始海温、再分析场及逐轨文件不随稿件分发。

## 数据与限制

- NOAA PSL OISST 的 44 个年度子集逐年匹配 Phase 26 的 [提取校验值](../phase_26_sst_validation/source/download.csv)。audit.csv 中 cutoff 为最后使用的日期，距季初 31 天。每季一次拟合不含未来资料。M 的未过阈值编码为上限加一。滚动窗口只改变拟合系数所用年份。H 保留长期历史。
- [GLORYS12 清单](ocean_sources.json) 含 120 个月，月均场取最近原生节点。4 个深层分块请求返回 403，按缺测保留。2024 年 8 月的混合层厚度、表层和约40 m温度与 Phase 16 对照，掩膜相同且绝对误差小于 0.000002。不同变量仅在各自覆盖范围估计，年际相关使用十年齐全的格点。最大降温梯度和相应层段中点是离散剖面指标。等深低温区无法刻画整个冷水团。
- [ERA5 清单](era5_sources.json) 含 160 个时次，取四个相邻大气节点均值，海岸附近可能混入陆地信号。风速由两个分量求模。净热通量按短波、长波、感热及潜热的小时累计量代数和除以3600计算，向下为正。四个时次相隔六小时，仅代表稀疏天气样本。
- [三年观测来源](obs_sources.csv) 与 Phase 26 的 [2024 年逐日表](../phase_26_sst_validation/analysis/pass_means.csv.gz) 配合使用。iQuam 采用平台类别 2、3、4、6、8 和质量等级 5，2025 年 4、7、10 月用 fv01.0，其余新增月份用 fv02.0。2025 年10月筛选后没有记录。AMSR2 屏蔽陆地、海岸、海冰及缺测，按升降轨日均。现场资料先按昼夜汇总。共同格点日仅表示同一 UTC 日。2024 年原稿 459 对来自四个月所有日期，本轮三年比较每月固定四日，因此 2024 年仅有 56 对。站点沿用原稿日值。另见[渤海春季 93 份文件](spring_sources.csv)。外部产品与网格分析可能共享资料。
- spring.csv 的 target 表示按结束日选样，inside 表示两日同季。训练期与验证期配对规则可独立切换。拟合系数表的列遵循模型名称中的变量顺序。重采样区间以现有拟合为条件。等样本量对照仅在记忆估计中移除1982年，按历史年循环选择连续的结束日，配对仍从真实日历回溯，40次重复仅反映选样敏感性。
- 待作者确认署名、单位、基金、利益冲突、数据许可、AI 披露和期刊格式。参考文献为工作稿，尚需按目标期刊规范核定著录信息。
