# 渤海春季持续性预报技巧空间排序

## 复算归档结果
建议在 Python 3.11 或更新的兼容环境中安装 requirements.txt，需系统 Cairo 库与中文字体（如 Linux 的 libcairo2、fonts-noto-cjk）。在解压目录执行

    python -m pip install -r requirements.txt
    python ols_check.py
    python bohai_map.py
    python figures.py

ols_check.py 由 inputs.csv 复算训练系数、D、D′、H、T、I 与表1，核对 coefficients.csv 和 predictions.csv，写出 training.csv 和 annual_metrics.csv。loss_pct 单位为百分数。图1从 predictions.csv、nodes.csv、etopo_shelf.npz 重建，输出 Bohai99.png、Bohai99.pdf、Bohai99_values.csv。与归档 Fig1_values.csv 对照。pct 为逐年技巧的百分位平均，delta 为跨季减季内的天数，node_land 为最近节点陆地标记。图2～5使用归档表和复算表。附图S1及 satellite18.csv 取自原归档。

输入及完整上游分析见 [固定提交](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/tree/e69631607fbc88f2dd63297f51a1de33e30b5314/reproducibility)。phase_26_sst_validation/source 提供 ETOPO1 子区，phase_28_bohai_validation 提供 OISST 秩与预测，phase_29_bohai_skill 提供物理诊断、卫星及基线对照。包内不含全球原始场。所有统计均为回顾性。直接基线属事后对照，2026年已评分。

## 可选方案 A，未用于本稿

    python era5_daily.py era5_daily.nc --out era5_results

自备 ERA5 单层逐日平均 NetCDF。参考 [ECMWF ERA5 变量表](https://confluence.ecmwf.int/pages/viewpage.action?pageId=228862799)。按实际覆盖时段生成 UTC 自然日均值，特别核实期末时间戳的跨日归属。日期标记为当天00时，覆盖2016～2025年每年2～5月。time、lat、lon 也可命名为 valid_time、latitude、longitude。以 0.25° 规则经纬网覆盖 117～123°E、36～41°N。输入须为已核实符号的平均率，不能直接使用 J m⁻² 累积量。
- msnswrf、msnlwrf、msshf、mslhf 分别为净短波、净长波、感热和潜热通量，W m⁻²，均向下为正。求和后按每日 86400 秒积分为 MJ m⁻²。
- metss、mntss 是向东和向北的日均湍流应力，N m⁻²。先插值分量再取模，之后对空间及日期平均。该量与逐时模的平均有别。
- lsm 为同网格静态二维陆地比例。对每个 OISST 中心的四个邻点仅保留 lsm < 0.5 者，以等权重重新归一。没有海点则排除该格，按纬度余弦加权其余格点。coverage.csv 保存邻点数和未归一面积权重。该方案是拟议的沿岸处理规则，须核查海岸覆盖，不能把分辨率视作有效观测密度。缺日、海点缺值或单位异常会停止计算。
- 仅读取 annual.csv 的 year、temp、density，即原86点 GLORYS12 五月减二月的温差和密度差增量。温差为浅减深，密度差为深减浅。ERA5与GLORYS12为空间支持可能不同的区域序列，不能解释为逐点配对。与原方案的差异还包括海陆掩膜和权重变化。
- daily.csv 和 annual_era5.csv 对应日与年，ranks.csv 为四组 Spearman 相关及逐年删除值，loo.csv 列有效次数及范围，常量序列标为 undefined。Fig4_ERA5 为方案 A 诊断草图。核实实际输入、符号、样本量及结果后才可更新第2.4、3.3、4.2节、图1b、图4及S2。图3现为统计对照图。
