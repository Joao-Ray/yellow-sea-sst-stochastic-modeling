# 黄渤海海表温度异常的记忆特征及其可预报性研究

[英文审阅稿](manuscript/Manuscript_JOUC.pdf) · [Word](manuscript/Manuscript_JOUC.docx) · [中文稿](manuscript/Chinese_Translation.docx) · [补充材料](manuscript/Supplementary_Material.pdf) · [技术路线](teacher_review/TECHNICAL_ROUTE.pdf)

**状态为导师讨论稿。** 研究目标为 Journal of Ocean University of China。未投稿。teacher_review 是计算前方案，后续结果以 manuscript 和 results 为准。原有22个阶段保持不变。

## 主要判断

去趋势后，全区区域均温的异常相关从冬季起算到首次低于或等于约0.37需79天，夏季23天。3年与5年分块的冬夏差区间下端均大于0。剔除报告冰覆盖较高的日期会改变渤海估值，完整冬季和无冰日代表的样本不同。区域平均掩盖部分局地波动。不能把这些时间当作一次异常持续期或天气预报的保证期限。

以异常持续为参照，7天自回归改善4.73%，2024和2025年失效。训练期各格点全年记忆与下一年7天预报相关性的空间关系为五正五负。较粗的空间平均改变结果。现场与卫星覆盖不同，未证明独立业务预报效果。当前最可写的贡献是报告季节差异，并直接检验其对预报的有限指示作用。未证实首创或混合层热阻尼因果关系。

## 结果索引

- results/qc、annual、trends 为日历完整性、年均温和趋势。温度℃，变化率按十年。
- memory、acf 和 grid 为起始季节记忆、滞后曲线和空间估计。格点春季有一处90天内未过阈，保留缺值。memory 的 trend_decade 是全年背景趋势，各季重复。lo/hi 为400次按起始年份抽样的描述区间。冬夏配对的分块敏感性见 logs/robust.txt。sensitivity、spectrum、physics 提供去趋势、功率谱及物理对照。
- skills、paired、intervals、horizon 是区域均温误差、逐年配对、区间和相关阈值敏感性。spatial 先计算格点误差后面积平均，不能直接比区域均温误差。link、link_grid、blocks 检验年际空间关系。external 及 external_daily 报告同一验证样本内的配对模型误差。年重抽样区间按年份等权，点估计按日等权。
- figures 有8组独立图，每组TIF、PNG、SVG、PDF，静态及渲染检查在 logs/qa.txt。历史主张另见 historical_review。
- 早期提交578508f训练边界错误，禁用该版预测结果。修订后每年1月1日前30天为拟合排他截止，所有训练标签均早于最早起报，见 logs/boundary.md 与 logs/check.txt。最终输出由修正脚本实际重跑。旧阶段AR、树模型和本轮参数不同。

## 复现

使用干净完整克隆、Python 3.12、requirements.txt 所列包、LibreOffice、Pandoc、Noto CJK、Liberation Sans 与项目锁定技能。先在仓库根目录执行 python reproducibility/phase_08_nature_skills/scripts/install_skills.py。切换至本目录，用 sha256sum -c SHA256SUMS 检查交付快照。在副本上运行 bash reproduce.sh /absolute/cache fetch 获取数据并重建。已下载后可省略 fetch。网络、字体、线程和版本可影响末位及文件字节。缓存存储约数GB原始及派生数据。数据下载按文件续算。主模型按年拟合，重启时会重新拟合。历史整理、文献和导师计划分别用 history.py、search.py 和 teacher.py，在线题录会变化，未纳入主复现流程。图件引用上级历史目录，请保留完整项目。

## 仍需完成

改进近岸与结冰分区，增加训练窗口和季节参数敏感性，补多年混合层、平流及湍混合约束，做共同日期和接近同位置的跨产品匹配。需要补中文及近期JOUC研究的全文对照。作者、单位、基金、声明由实际作者核实。已有模拟评审按当时稿件保留，参见 reviews/REVISION_CHECKLIST.md。
