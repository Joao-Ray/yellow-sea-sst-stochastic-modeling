# 八幅图件

统一由 figures.py 生成，每幅为独立单坐标图，6.45 × 3.23 英寸。PDF 与 SVG 矢量，PNG 和压缩 TIFF 300 dpi。使用 Python，字体为可编辑文本，geometry.json 为 Matplotlib 实测轴框。QA.py 只保留实际显示范围内的刻度，qa.log 检查文本框碰撞、越界和字号。outside_ticks.log 是早期把轴外虚拟刻度也列入检查的结果。视觉检查另用整页栅格预览。正文以研究问题排序，编号保留原研究计划。

|图|证据与来源|不能支持的结论|
|---|---|---|
|1|物理假说，S7 变量关系和绘图脚本|观测到热通量|
|2|历史，lags.csv，站点 A 日变化与 B 在 t+lag 的日变化相关|共址仪器误差或传播速度|
|3|理论，precision.csv，Phase 17 定理一|现场 AR 参数|
|4|条件相图，physical.csv，S7，边界不包含等号|黄海真实阈值|
|5|有限枚举，S5，图中 A 与 B 只买一次|任意期望成本策略|
|6|严格界，comparator/bounds.py、replay17.log、lower.py、check.log。图中 Phase 16 base 为原 30.3443，另有细化版 29.6089|精确 V 或置信区间|
|7|描述统计，lags.csv 的 lag=1，分母在 sync.csv|独立验证，未达到原计划|
|8|压力模拟，stress.csv，标称截距，仅前三个相关设置，完整失败数据在表内|统一误差带|

未对原始图像做增强，无 AI 生成观测图。相同站点及模拟随机数的复用写入正文。未做期刊生产系统的字体或色彩认证。

pdfcheck.py 以独立的 pdfplumber 环境核对 8 张图和 11 页稿件的字符边界。pdfcheck.log 中无越界。独立图可提取的最小正向文字为 6.3 pt，主文图的最小正向文字约为 6.31 pt。仅此检查不能发现每一种图线遮挡。

固定版 PyMuPDF 下载也发生超时，故未完成技能自带碰撞脚本。替代检查 linecheck.py 用 pdfplumber 读取成图 PDF 中非填充描边的折线段与字符内缩框，八图均无相交，详见 linecheck.log。它不判断填色或曲线内插的所有遮挡情形。
