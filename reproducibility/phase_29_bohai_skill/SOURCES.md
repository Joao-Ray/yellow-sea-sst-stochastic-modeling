# 资料与文献核查记录（2026-12-20）

## 现场与遥感
|入口|判定与可核查材料|
|---|---|
|[NOAA iQuam 2.10 月目录](https://star.nesdis.noaa.gov/pub/socd/sst/iquam/v2.10/)|station_sources.csv 保存2016—2022年春月文件URL、散列与筛查计数，后四年接 ../phase_28_bohai_validation/station_sources.csv。first_station.csv 记录早期统一尝试 fv02 的失败。第一次解析目录仅识别01/02，遇201705停止，终版按目录逐月解析含两位版本。只计最终成功的月份。未通过记录不能解读为没有布站。|
|[环渤海9个岸站研究](https://www.haiyangkaifayuguanli.com/html/2015/12/20151207.html)|公开统计分析，未取得检验年逐日序列与质量标识。|
|[渤海海峡南部10 m浮标研究](https://journals.ametsoc.org/view/journals/atot/37/4/jtech-d-19-0091.1.xml)|有观测描述，缺可核对的原始时序、网格匹配和同化史，不以图读数。|
|[渤海航次](https://doi.org/10.3389/fmars.2023.1247579)、[WOD](https://www.ncei.noaa.gov/products/world-ocean-database)|前者为夏季，后者仅核到剖面库入口，未证实春季连续日覆盖。未对WOD作全库逐条筛查。|
|[OISST](https://www.ncei.noaa.gov/products/optimum-interpolation-sst)、[ODYSSEA](https://doi.org/10.48670/mds-00329)|NOAA说明2021年10月前向生产改用ACSPO，故ACSPO不能当独立参考。多源产品无法排除输入重叠，标志16/17只限制目标来源，不消除OISST的起报和气候背景共享。未做逐轨去重。原分块清单 slstr_sources.json、sat_sources.csv 及筛选表在上阶段，18个分块失败和ACSPO缺3月沿用。|
|原始OISST及地形|../phase_26_sst_validation/source/DATA_MANIFEST.csv、../phase_26_sst_validation/analysis/geography.csv 和上阶段 oisst_source.csv。仅取 region=0 做研究。|

## 物理量
[NCEP/NCAR](https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/surface_gauss/) wind_sources.csv 中20个文件，uflx、vflx单位N/m²。继承上阶段 flux_sources.csv、nodes.csv 和 energy.csv。三海洋节点以59、2、1加权，不能重建沿岸风场。此前ERA5抽样仅季度个别日，不插补为连续值。GLORYS12温盐取1/12°原生格点，ocean_sources.json 和 salt_sources.json 保存端点及分块校验。四个温度块403位于垂向块16、17，所用两层索引49、42对应块24、21，以连续有效的86个位置为限。[TEOS-10](https://www.teos-10.org/pubs/gsw/v3_04/html/gsw_sigma0.html)计算位势密度异常。月均两层不足以推算耗散率。mlotst属性仅标明密度定义，不能从重复编码反推截断算法。

## 检索与筛选
[官网过刊](https://www.hyxbocean.cn/archive_list.htm)以2022—2026为窗口，按可见卷期逐期读取题名。journal.py 的正则覆盖海温、海表温度、海面温度、渤海、混合层、层化、持续性、热通量、温跃层、黄海冷水团。首轮请求和超时重试见 first_journal.csv、retry_journal.csv，最终 journal.csv 按期留存候选或无命中。仅检索题名，别名及正文可能漏检，卷期动态更新。以期页所载摘要和作者、卷页及DOI核对以下对照，未逐篇复现实验。

|论文入口|本文区别|
|---|---|
|[董岳等，2022](https://doi.org/10.12284/hyxb2022043)|跨季重现机制与历史衰减时间的增量排序价值是不同问题。|
|[毛志华等，2023](https://doi.org/10.12284/hyxb2023040)|像元质控影响产品比较，本文固定格点分开同日与全季。|
|[任春宇等，2023](https://doi.org/10.12284/hyxb2023023)|多尺度锋面诊断提供方法背景，海区、目标均不同，未移用机制结论。|
|[张宇等，2024](https://doi.org/10.12284/hyxb2024034)|预报海温场，本文预报技巧排序。|
|[王嘉诚等，2025](https://doi.org/10.12284/hyxb20250133)|高频实测湍流与盐度剖面有直接过程证据，本文只有月平均密度差。|
|[张洁等，2026](https://doi.org/10.12284/hyxb20260006)|侧重夜间融合，提高融合精度并不直接回答排序问题。|

英文检索使用 Bohai Sea SST persistence forecast skill memory spring prediction rankings、Bohai sea thermal stratification tidal wind mixing、Bohai Sea buoy temperature cruise CTD data 等组合。筛选异常持续性、渤海预报、季节内过程和参考资料可比性。核查 [Bulgin et al.](https://doi.org/10.1038/s41598-020-64785-9)、[Hu et al.](https://doi.org/10.3390/jmse11112096)、[Shi et al.](https://doi.org/10.1016/j.ecss.2026.109718)、[Huang et al.](https://doi.org/10.1175/JTECH-D-22-0081.1) 的Crossref题录。国际检索为定向检索，未进行数据库穷尽查新。独立贡献限于相同日期、格点和冻结系数下，对照基线压缩与成对错序。不能宣称首创排序指标或发现新混合机制。
