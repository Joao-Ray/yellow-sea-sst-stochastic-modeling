# 渤海春季海温记忆对持续性预报技巧空间排序的影响

[Word](Phase29_CN.docx) · [PDF](Phase29_CN.pdf) · [正文](manuscript.md) · [分析约定](PROTOCOL.md) · [来源及文献](SOURCES.md) · [独立模拟审稿及回复](REVIEW.md) · [投稿准备度](SUBMISSION.md)

由 research/phase-28-bohai-validation 的 4a1814e7fcfaf469e027b3f4b5562eec0c0f68ba 分出。旧版未改。只研究渤海原99点，模型冻结。2016—2025年经历过探索，2026年已经使用。本次没有新的独立留出。尚未投稿。

**主要结果**　对比七天持续性技巧的格点次序，十年平均错序率为历史回归H与直接平均D各41.42%、跨季T为39.90%、季内I为51.58%。更新至前一年的直接平均D′为40.72%。删去任一年，D′减T的差值为−0.56至2.45个百分点。2026年D′、D、T、I分别为26.70%、28.32%、37.54%、36.46%。现有样本不支持稳定的排序增益。2016—2026年33份春季iQuam文件在研究格点无合格匹配。

## 离线复核

在完整分支的本目录执行。只做离线复核时，保留同级 phase_28_bohai_validation 完整目录即可。使用 Python 3.12、Linux 和 sha256sum。以下安装限单独虚拟环境。论文和图件重新生成后时间戳或字体子集会改变文件散列，应先核验归档，再在副本中重建。

~~~bash
python -m venv /tmp/bohai29env
source /tmp/bohai29env/bin/activate
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python verify.py
~~~

verify.py 核对两阶段清单，执行前期离线验证，临时重算全部错序、时间窗口、删年、删点、温盐密度、应力及浅水表，核对月文件、卫星分块、561个格点日、正文数字、Word原生表及PDF页图。无需重新下载。年度平均误差按均方取根，秩相关与错序率按年份平均。

|证据|复算入口与输出|
|---|---|
|图1|[四联图 PDF](Fig1.pdf) · [600 dpi PNG](Fig1.png) · [数据](Fig1_values.csv) · [脚本](bohai_map.py)。pct 为逐年技巧百分位的十年平均（%），delta 为跨季减季内记忆的十年平均（天）。2026年仅用于标出507、586号格点。|
|图2，表1|pairs.py 从前期 inputs.csv、predictions.csv 生成 pairs.csv。表1来自前期 baseline.csv。checks.py 生成 sensitivity.csv，recent_mse先平均后开方。delete列为删去对应年，正数为记忆模型错序较少。|
|图3|前期 predictions.csv、scores.csv、ranking.csv、decomposition.csv。旧版等样本量检验用 ../phase_28_bohai_validation/equal_count.py，目标年扩展训练时复用种子2809产生的各历史年起点。|
|图4|physics.py 从 layers.csv.gz、stress.csv 和前期 energy.csv 生成 annual.csv、delete_one.csv、spatial.csv、shallow.csv。shallow的True为深度≤10 m。密度单位kg/m³，温差℃，风应力指标N/m²，热量MJ/m²。|
|图5，附图S1|前期 reference_scores.csv、reference_cells.csv 及本期 checks.py 生成的 satellite18.csv。后三列为删除该行后H与T的相关差。satcheck.py、raw_match.py 提供来源、像元计数及逐日温差。|
|现场与文献|stations.py 逐月调用原质控。见 station_sources.csv、in_situ.csv、前期同名表及 SOURCES.md。journal.py 为官网逐期检索，网页变化会影响匹配。|

## 重建与下载

在工作副本执行。图文重建需要 Noto Sans/Serif CJK、Liberation Serif、LibreOffice 和 Cairo 动态库。图1还需保留 phase_26_sst_validation/source/etopo_shelf.npz。执行顺序如下。

~~~bash
python pairs.py
python physics.py
python checks.py
python bohai_map.py
python figures.py
python supplement.py
bash render.sh
~~~

以下为按需联网重采，在完整仓库运行。原始文件可能更新，需对照各来源清单，不能以新版本覆盖归档。

~~~bash
python stations.py
python wind.py /tmp/wind29
python ../phase_27_seasonal_physics/ocean.py /tmp/ocean29
python salt.py /tmp/ocean29
python extract.py /tmp/ocean29
python audit_sat.py /tmp/sat29
python satcheck.py /tmp/sat29
curl -fSL https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.day.mean.2026.nc -o /tmp/sst2026.nc
python raw_match.py /tmp/sst2026.nc
python journal.py
~~~

前期原始海温下载与拟合见[Phase 28](../phase_28_bohai_validation/README.md)。从该步骤得到 origin2026.npz 后可执行 python satcheck.py /tmp/sat29 /tmp/p28 复算逐日异常相关。此次另行尝试重取1982年起的年度NCSS，首批并发请求150秒无返回，重试未得到可用历史序列。使用存档秩和预测重算，不声称已从原始日值重建所有历史。2026年全年文件重新读取前151日并通过原散列。卫星重取限2026年，六个不可读变量块与原清单一致。未取得独立实测真值。

## 出版说明

研制流程遵循 AGENTS.md 指定版本 53cecc0d65c9a0113bd34e00e1e0567c8c38f60e，已运行安装器并核验目录。采用Python制图、证据分级写作、来源和引文核对及三份隔离模拟审阅。期刊格式依官网提供的文件，详情见投稿准备度。

These data were obtained from Copernicus Marine Service and produced by the Centre de Recherche et d’Exploitation Satellitaire (CERSAT), at Ifremer, Plouzané (France).
