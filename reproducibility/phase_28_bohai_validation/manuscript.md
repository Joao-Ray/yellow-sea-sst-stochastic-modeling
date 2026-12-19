# 渤海春季海温记忆对持续性预报技巧空间排序的影响
**摘　要**　海表温度异常的衰减时间能否帮助识别七天持续性预报表现较好的海区？本文利用1982—2026年渤海99个格点的逐日海表温度，比较两种春季记忆估计方法。以历史技巧的回归预测为基线，固定2001—2014年拟合的模型，在2016—2025年进行回报检验，另留出2026年春季。允许配对起点落在冬季时，前十年技巧百分位预测的均方根误差降低0.79%，限定两日均在春季时增加1.83%。2026年两种模型的误差分别降低0.90%和4.19%，但预测与OISST验证技巧的空间秩相关由历史基线的0.605分别降至0.363和0.390。回归基线预测集中在中位数附近。补充检验发现，直接采用历史平均百分位，十年回报和留出年的误差均低于两种记忆模型。春季平均上层温差与两种记忆估计之差呈空间正关联，去除格点和年份均值后未见相同关系。现有结果未显示海温记忆能稳定改善渤海春季的技巧排序。
**关键词**　海表温度；异常持续性；预报检验；海洋层化；渤海
## 1　引言
对某一海区进行海温预报时，最简单的做法是将今天的海温异常延续到未来。海表温度异常的持续性具有显著的时空差异[1]。若已掌握各处持续性预报过去的表现，能否根据异常衰减时间进一步判断下一季哪些地方的预报技巧较高？这个问题涉及两项不同的任务。一项是预测各格点在全海区所处的百分位，另一项是排出格点之间的先后次序。
渤海春季适合检验这两项任务的差异。春季上层增温改变海水垂向温差，混合层厚度同时受海气界面过程影响[2]。以3月中旬为结束日、相隔45天的海温异常配对，起点位于冬季。基于这类配对估计的记忆可能保留冬末海洋状态的信息。若将两个日期都限定在同一春季，能用于长滞后估计的样本又会减少。
本文将研究范围限定在渤海春季。首先固定七天技巧样本，比较两种记忆定义的预测结果。其次通过统一预测值的秩尺度，区分幅度调整与顺序改善。另用未经回归缩放的历史平均百分位检验对照模型的影响。最后利用逐日海表净热通量、月平均上层海洋结构和多源卫星资料，判断物理解释与观测覆盖能够支持哪些结论。
---
## 2　资料与方法
### 2.1　研究区域和异常持续性预报
使用美国国家海洋和大气管理局逐日最优插值海表温度（OISST）分析资料[3]，水平分辨率为0.25°，时段为1982年1月1日至2026年5月31日。沿用黄渤海研究网格，在Marine Regions编号4303多边形的651个海点中，选取纬度φ不低于37.5°N、经度小于121.15−0.2（φ−38.5）的99个格点作为渤海样本。经纬度以度为单位，边界为地理近似。
每年3月1日至5月31日共92天。自1996年起，在各格点用1982年初至春季开始前第31天的全部日值拟合常数、线性趋势和六对年周期谐波。以2026年为例，最后进入拟合的日期为1月29日，随后30天留空。逐日分析值减去拟合背景值得到异常。对每个春季，用目标日异常与七天前异常的皮尔逊相关衡量持续性技巧。使用全部92个目标日，包括起报日在2月的前七天。
### 2.2　日期配对与预测模型
对训练期内1至90天的各个滞后，逐日回溯，将此前历年符合条件的配对合并，取异常相关首次不高于1/e的日数作为记忆。未达阈值者记为91天并列排序。跨季定义限定配对结束日在春季，允许起点在冬季。季内定义要求两日均在同一春季。目标年为y时，记忆配对的结束日来自1982年至y−1年各春季。两端均减去为y拟合的背景，缺少起点的配对舍去。2026年模型的最后一个结束日为2025年5月31日。例如，2025年3月15日与1月29日相隔45天，仅跨季定义保留此对。
把当年技巧与各记忆指标分别转换为中心化百分位，计算式为（平均秩−0.5）/99−0.5。对目标年y，历史指标取1996年至y−2年逐年技巧百分位的平均值，历史技巧沿用各年当时拟合的背景。基线模型H仅用历史指标，模型T和I分别加入跨季和季内记忆百分位。三个模型均用2001—2014年所有格点年合并拟合无截距最小二乘回归。拟合后系数固定，输入逐年更新。事后另用历史指标本身作为预测值D，检验基线缩放的影响。
2016—2025年已用于分区和季节探索，记忆定义的比较属于事后分析。2026年单独留出，在评分前记录样本与模型规则，未根据结果调整系数。全程使用事后归档资料，未验证产品首发时效。
### 2.3　误差与排序的评价
以格点年等权计算技巧百分位均方根误差（RMSE）。增益为100×（1−扩展模型RMSE/基线RMSE），正值表示误差下降。排序另以逐年预测值与验证技巧之间的斯皮尔曼秩相关评价。事后再把预测值转换为中心化百分位，检查消除离散程度差异后的误差。该转换只利用预测值的次序。
---
对十年增益差同时抽取连续两年循环块和1°×1°空间块。对2026年仅重抽13个空间块。每次配对使用相同抽样权重，固定原样本的秩与模型系数，共重复5 000次，取中央95%范围。单年范围只反映空间权重敏感性。多个格点受同一天气过程影响，不能将格点数当作独立重复次数。保留原计算精度，另将预测值四舍五入到小数点后12位后合并并列秩，两时段各模型的相关系数保留三位小数时不变。
### 2.4　海气热通量与上层海洋结构
从NCEP/NCAR再分析资料[4]提取2016—2025年每日向下和向上短波辐射、向下和向上长波辐射、潜热和感热通量。净热通量以向海洋输入为正，由净短波加净长波再减去向上的潜热和感热通量得到。2月1日至5月31日连续积分，每日平均通量乘以0.0864后累加，单位为MJ/m²。
再分析高斯网格约为1.9°。99个格点的最近邻对应六个节点，掩膜判定其中三个为海洋，分别对应59、2和1个格点。以格点数为权重得到区域热通量指标，另比较三节点等权、单独使用中心节点以及排除中心节点的结果。该指标不用于解释单个近岸格点的能量收支。
采用GLORYS12月平均再分析场[5]，在最近原生节点提取密度定义的混合层厚度（mlotst）和0.49 m、9.57 m位温，后两者之差为上层温差。分别有98和86个格点具备混合层和两层温度资料。计算5月减2月的区域平均变化，与逐年净热输入求秩相关，逐次删除一年检查敏感性。另考虑月平均时点，2月第d天按d/当月天数加权，5月按1−d/31加权，中间两月取1。补充检验仅对热通量与温差共同覆盖的格点取平均。
空间比较中，逐年将记忆差值（跨季减季内）和上层温差的空间秩分别对水深与离岸距离的秩作线性回归，比较残差的相关。水深与离岸距离来自ETOPO1[6]。年际比较则分别去除各变量的格点均值和年份均值并加回总平均，求剩余量的皮尔逊相关。
### 2.5　卫星资料与现场观测
海温产品的比较会受到参考资料和重采样方法的影响[7]。本文使用哥白尼海洋服务的0.1°全球多传感器三级合成海温（ODYSSEA），并依据数据源标志16和17单独抽取Sentinel-3A/B海陆表面温度辐射计（SLSTR）样本。另采用美国国家海洋和大气管理局0.02°晴空海温产品（ACSPO）检查2026年。两类产品均筛选质量等级5和−2至35 ℃的像元。ODYSSEA有18个变量分块未能读取，受影响位置按缺测处理。
---
在每个0.25°格点内按像元中心位置归组，格点边界取西、南边界并排除东、北边界。日均值至少需要5个有效像元。要求春季三个月均有记录且总计至少30天。对15天、45天以及更严格的像元阈值作敏感性检查。满足要求的格点不足10个时不报告秩相关。
将七天前的OISST异常与卫星温度扣除相同拟合背景后的异常求相关，作为卫星样本的技巧估计。保持格点集合不变，分别替换为相同日期和完整春季的OISST目标值。卫星资料只用于比较预测次序。2021年10月起OISST已采用ACSPO卫星输入[8]。即使仅选取SLSTR，起报和背景资料也仍与原检验共享。
另外筛查2023—2026年3月至5月的iQuam现场资料[9]。保留质量等级5、距最近网格中心小于15 km、平台类别为2、3、4、6或8、平台标识非空且海温在−2至35 ℃之间且海温标志最低位为0的记录。现场覆盖单独统计。
## 3　结果
### 3.1　两种记忆定义的回报结果
2016—2025年，模型T的技巧百分位RMSE较H降低0.79%，十年中八年降低。模型I的合并误差增加1.83%。两种增益相差2.62个百分点，配对重采样范围为−1.73至6.95个百分点。同期H、T和I的年平均空间秩相关分别为0.241、0.291和−0.044。T的秩相关在六年高于H，少于误差改善的年份数。T较H的平均秩相关高0.050，配对重采样范围为−0.124至0.234。
![Fig1](Fig1.png)
> 图1　渤海春季技巧百分位误差降幅与空间秩相关。灰色区为留出的2026年。图a以回归基线H为参照，图b比较三种模型与OISST验证技巧的空间顺序。
> Fig. 1　Changes in percentile RMSE and spatial rank correlation in spring. Shading marks the 2026 holdout.
---
### 3.2　留出年份的误差与排序
在留出的2026年，H、T、I的技巧百分位RMSE依次为0.2877、0.2851和0.2757。相对于H，T和I的误差降幅为0.90%和4.19%，空间块重采样范围分别为0.22%至2.02%和0.44%至7.00%。同一年，三个模型的空间秩相关依次为0.605、0.363和0.390。T、I相对于H的秩相关差值范围分别为−0.412至0.054和−0.525至0.137。两个范围均跨零。
![Fig2](Fig2.png)
> 图2　2026年春季渤海技巧百分位的幅度与排序。虚线为相等线的一部分。图b将各模型的预测值重新排为中心化百分位，模型使用的资料和格点集合均保持不变。
> Fig. 2　Predicted and verified skill percentiles in 2026 and errors after converting predictions to ranks.
> 表1　各模型的技巧百分位误差与空间秩相关。十年误差合并计算，秩相关为逐年均值。D为事后对照。
> Table 1　Pooled percentile RMSE and mean annual spatial rank correlation by model.
|模型|十年RMSE|十年秩相关|2026年RMSE|2026年秩相关|
|---|---|---|---|---|
|H　历史回归|0.2883|0.241|0.2877|0.605|
|T　跨季记忆|0.2861|0.291|0.2851|0.363|
|I　季内记忆|0.2936|−0.044|0.2757|0.390|
|D　直接平均|0.2833|0.241|0.2472|0.605|
直接使用历史平均百分位D，两个时段的RMSE均为四者中最低（表1）。2026年，T和I相对D的误差分别增加15.35%和11.53%。H将D乘以0.0182，保留次序，却大幅缩小了预测值的变化范围。H的预测标准差仅为0.0016，T和I分别为0.0101和0.0416，均小于验证百分位的标准差0.2887。
令p为预测百分位，y为验证百分位，尖括号表示在格点上取平均。均方误差可写成〈y²〉＋〈p²〉−2〈py〉。从H到I，〈p²〉增加0.00173，2〈py〉增加0.00851，后者足以抵消前者，因而误差下降。把三个模型的预测值分别重新排序并转换为百分位后，RMSE依次为0.2565、0.3257和0.3189，历史基线的误差最小。此时误差和秩相关由同一组秩确定，二者不能当作两份独立证据。
### 3.3　冬春热输入和上层结构演变
2016—2025年共覆盖1 203个2月至5月的日值。多年平均净热通量在2月为−29.4 W/m²，3月转为106.9 W/m²，5月达到205.8 W/m²。同期上层平均温差从−0.19 ℃增至1.23 ℃。
---
![Fig3](Fig3.png)
> 图3　逐日累计净热输入和冬春上层温差变化。阴影为各日累计值的十年极差，曲线为中位数。图b每个点代表一个年份，上层温差为0.49 m温度减9.57 m温度。
> Fig. 3　Cumulative net heat input and February to May changes in the upper-ocean temperature contrast.
各年2月至5月累计净热输入为971至1 403 MJ/m²，平均为1 218 MJ/m²。净短波、净长波及湍流热通量的平均贡献分别约为2 173、−824和−130 MJ/m²。净热输入与0.49 m温度升幅的年际秩相关为0.358，与上层温差增量为0.030。限制在二者均有资料的61个格点后，后一个相关为0.079。
采用两端月平均的时间权重后，热输入与上层温差增量的相关为0.018。逐次删除一年，原积分对应的相关在−0.333与0.150之间。中心节点占原权重的59/62，剔除中心节点或按三个节点等权计算时，相关均为−0.152。可见，季节平均的增温和温差增大没有表现为稳定的年际关联。
控制水深和离岸距离后，春季上层温差与两种记忆估计之差的年空间偏秩相关中位数为0.291，十年均为正。去除格点和年份均值后，两者相关为−0.124。两项分析的样本维度和统计量不同，空间关联不能直接外推到年际变化。
混合层厚度的编码步长约为0.153 m。5月的980个有效格点年中，572个取同一数值10.529 m。资料未能充分区分这些浅海格点的混合层厚度，本文不据此解释海温记忆变化。
### 3.4　外部观测的覆盖与参考资料敏感性
在每个格点日至少5个合格像元、每季至少30天且三个月均有覆盖的条件下，2016—2025年ODYSSEA各年有37至69个合格格点。模型T的排序相关仅在2016、2017和2021年超过H。SLSTR单独筛选后，十年中仅五年达到十个格点的最低要求。
---
![Fig4](Fig4.png)
> 图4　不同参考资料下的空间秩相关。图a为各年符合条件的多传感器样本。图b固定2026年的18个格点，依次采用卫星、相同日期的OISST和完整春季的OISST估计技巧。
> Fig. 4　Spatial rank correlations against satellite estimates and two OISST references for the same cells.
2026年多传感器资料有18个合格格点，共561个格点日。H、T和I相对于卫星样本的排序相关依次为0.703、0.529和−0.397。采用相同格点和日期的OISST时，三者变为0.484、0.373和0.040。保留格点并用全季OISST时，三者为0.523、0.352和0.104。H在三种对照中均居首位，I的相关符号随参考资料而变。
覆盖要求影响样本构成。保持每天至少5个像元，将所需天数改为15天或45天，多传感器样本分别有67个和0个合格格点。保持30天要求而将每日像元数提高到7个，只有3个格点合格。按主标准，SLSTR仅有2个格点。探索性地放宽至每天1个像元，SLSTR有76个格点，H、T和I的相关分别为0.636、0.451和−0.098。不同门槛对应的空间范围不同。
ACSPO只取得2026年4至5月资料，99个格点共有5 201个格点日满足像元数要求。缺少3月，未作整季评分。12份iQuam月资料中，有64 624条记录通过黄渤海全网格筛选，其中没有记录匹配到渤海99个格点。现有资料无法给出独立现场检验。
## 4　讨论
### 4.1　记忆估计的季节边界
2016—2025年，跨季记忆空间中位数在45至49天之间。以45天滞后为例，每个完整年份的92个春季结束日中，45个对应的起点位于冬季。季内估计只保留余下47对。改变配对规则会同时改变资料的季节组成与样本量。
---
为区分这两个因素，另对2016—2025年作等样本量分析。仅在记忆估计时略去冬季资料不全的1982年。对每个滞后k，每年在春季循环选取连续的92−k个结束日，再按实际日历向前配对。各年起始位置独立随机抽取，同一年各滞后共用起始位置。按原时段重新拟合并重复40次。季内定义的误差降幅为−2.07%，随机选取结束日的降幅中位数为0.80%，范围为−2.03%至3.09%。即使配对数相等，选取哪段日期仍能影响结果。这一范围仅反映选样敏感性。
T中记忆项系数为−0.0294，I中为0.1464，历史项也由0.0330变为−0.0792。因而两个模型的差异包括历史指标权重的改变。两者均未超过D的误差表现，因而不能把相对H的误差降幅解释成记忆独有的预测贡献。预报人员若要挑选技巧较高的海区，应直接检验排序，并同时报告参考样本覆盖率。
### 4.2　海洋过程与解释边界
渤海季节性热层化和斜压环流已有数值模拟研究[10]。高可攀等[2]考察海气界面变量对混合层深度反演的作用。本文考察的则是历史海温衰减时间在空间上能否指示未来的持续性技巧。两种记忆之差来自此前多年的资料，不能由验证年春季的热输入直接解释。
多年平均自3月起海表月均净吸热，表层较深层增温更快。净热输入只能约束表面能量交换，无法单独确定热量在垂向上的分配。混合、水平输运和盐度结构均可能改变温差。上层温差也不能完整表征密度层化。仅有10个春季，且热通量权重集中在一个节点，现有分析无法区分这些过程的贡献。
相同格点的不同参考资料给出了不同的相关系数，与海温对比研究提出的采样问题[7]一致。晴空筛选使有效日期与天气条件相关，产品又可能共享观测。主样本过少时，放宽门槛只能揭示样本敏感性。检验其余近岸位置需要更多具有连续春季记录的现场观测。
## 5　结论
以历史技巧回归值为基线，跨季记忆略微降低十年回报误差，季内记忆则增加误差。留出的2026年两者均降低误差，但空间排序均未超过基线。直接采用历史平均百分位时，两种记忆模型在两个时段均无误差优势。对海区筛选而言，误差降幅不能替代排序检验。上层温差与记忆差值的空间关联，尚缺乏相应的年际证据，不能据此推断热通量驱动了预报技巧变化。
---
**数据与代码**　原始分析场和观测来自NOAA与哥白尼海洋服务。逐年来源、质量筛选、模型系数、格点结果和制图程序见配套复算材料。海温合成资料的产品标识为SST_GLO_PHY_L3S_MY_010_039，DOI为10.48670/mds-00329。
**致谢**　感谢NOAA PSL、NCEI、STAR和哥白尼海洋服务提供资料。其中ODYSSEA产品的来源说明如下。These data were obtained from Copernicus Marine Service and produced by the Centre de Recherche et d’Exploitation Satellitaire (CERSAT), at Ifremer, Plouzané (France).
**人工智能辅助说明**　研究过程中使用生成式人工智能辅助编写与执行分析代码、检索文献、制图、撰写与修订中英文稿件，并开展内部模拟审阅。
## 参考文献
[1] BULGIN C E, MERCHANT C J, FERREIRA D. Tendencies, variability and persistence of sea surface temperature anomalies[J]. Scientific Reports, 2020, 10: 7986. DOI 10.1038/s41598-020-64785-9.
[2] 高可攀，章一扬，李志锦，等. 海气界面变量对西北太平洋日尺度混合层深度智能反演的影响[J/OL]. 海洋学报，2026，48: 1–14. https://www.hyxbocean.cn/cn/article/id/5aa0542b-0870-4c41-9391-fb7aaa7387f2.
[3] HUANG B, LIU C, BANZON V, et al. Improvements of the Daily Optimum Interpolation Sea Surface Temperature (DOISST) Version 2.1[J]. Journal of Climate, 2021, 34(8): 2923–2939. DOI 10.1175/JCLI-D-20-0166.1.
[4] KALNAY E, KANAMITSU M, KISTLER R, et al. The NCEP/NCAR 40-Year Reanalysis Project[J]. Bulletin of the American Meteorological Society, 1996, 77(3): 437–471. DOI 10.1175/1520-0477(1996)077<0437:TNYRP>2.0.CO;2.
[5] LELLOUCHE J M, GREINER E, BOURDALLÉ-BADIE R, et al. The Copernicus Global 1/12° Oceanic and Sea Ice GLORYS12 Reanalysis[J]. Frontiers in Earth Science, 2021, 9: 698876. DOI 10.3389/feart.2021.698876.
[6] AMANTE C, EAKINS B W. ETOPO1 1 Arc-Minute Global Relief Model[DS]. NOAA National Geophysical Data Center, 2009. DOI 10.7289/V5C8276M.
[7] HUANG B, YIN X, CARTON J A, et al. Understanding differences in sea surface temperature intercomparisons[J]. Journal of Atmospheric and Oceanic Technology, 2023, 40(4): 455–473. DOI 10.1175/JTECH-D-22-0081.1.
[8] NOAA NCEI. Optimum Interpolation Sea Surface Temperature[EB/OL]. https://www.ncei.noaa.gov/products/optimum-interpolation-sst.
[9] XU F, IGNATOV A. In situ SST Quality Monitor (iQuam)[J]. Journal of Atmospheric and Oceanic Technology, 2014, 31(1): 164–180. DOI 10.1175/JTECH-D-13-00121.1.
[10] HUANG D, SU J, BACKHAUS J O. Modelling the seasonal thermal stratification and baroclinic circulation in the Bohai Sea[J]. Continental Shelf Research, 1999, 19(11): 1485–1505. DOI 10.1016/S0278-4343(99)00026-6.
---
## Spring sea surface temperature memory and the spatial ranking of persistence forecast skill in the Bohai Sea
**Abstract**  Can the decay time of sea surface temperature anomalies help identify where seven-day persistence forecasts will perform well? We estimated springtime skill at 99 grid cells in the Bohai Sea from daily optimum interpolation sea surface temperature (OISST) data covering 1982 to May 2026. Models fitted over 2001–2014 used either a regression on historical skill alone or historical skill and one of two measures of memory. The first measure allowed lagged pairs ending in spring to start in winter. The second required both dates to fall within spring. Verification dates were identical. During 2016–2025, allowing winter starts reduced the root mean square error of skill percentiles by 0.79% relative to the fitted historical baseline. Restricting both dates to spring increased the error by 1.83%. The paired block resampling range for the difference included zero. In a separate retrospective holdout for spring 2026, the two models reduced error by 0.90% and 4.19%, respectively. Yet their spatial rank correlations with verified skill were 0.363 and 0.390, below the baseline value of 0.605. The fitted baseline strongly compressed historical averages toward the median. In a supplementary comparison, the unscaled historical average yielded smaller errors than either memory model over both periods. The spatial association between upper-ocean temperature contrasts and differences in memory estimates did not persist after removing cell and year means. Only 18 cells met the primary multisensor satellite coverage requirements in 2026. These results show why lower percentile errors alone cannot establish a better spatial ranking of forecast skill.
**Keywords**  sea surface temperature, anomaly persistence, forecast verification, ocean stratification, Bohai Sea
