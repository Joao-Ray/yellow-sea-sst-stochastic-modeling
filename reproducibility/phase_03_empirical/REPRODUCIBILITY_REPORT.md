# 重建与验证

## 计算边界

从 research/phase-02-theory 的 ad82735 派生。假设提交 e587e4f 早于本阶段主要复算。源代码、派生表和图可随分支传递。上游原始网格、许可不明资料、逐平台数据和可执行模型对象不进版本库。Linux x86_64，glibc 2.41，Python 3.12.14，核心版本见 configs/requirements.txt，底图及文本处理需 Poppler、Noto Sans CJK SC。新环境应先满足前两阶段的下载和历史代码依赖，再固定本阶段版本。不要载入来历不明的 pickle。日志不承诺恢复历史运行机器。

### 仓库根目录，离线

在新副本中运行，同名派生文件会更新。审计时实际执行的套件为 tests 加本阶段脚本，共 60 个通过，无失败或跳过。测试输出见 logs/tests.txt。覆盖训练期和网格哈希、未来输入拒绝、共同日期、排名总和、HAC 与 bootstrap 复算、Holm、球交约束、摄氏到华氏差值缩放、数值退化、混合核 PSD、两份协议和图表签名。前两阶段专用外部数据测试见各阶段既有日志。

```bash
export PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=reproducibility/phase_03_empirical
python "$D/scripts/figures.py"
python "$D/scripts/report.py"
python -m pytest -v tests "$D/scripts/test_empirical.py"
(cd "$D" && sha256sum -c configs/HYPOTHESES.sha256 PROSPECTIVE_PROTOCOL.sha256)
python "$D/scripts/review.py"
```

### 完整计算

先按 Phase 1 的 REPRODUCIBILITY_REPORT.md 恢复 /tmp/sst-samples，含逐日 RSS、逐月 iQuam、cube.npz、grid.npz、yellow_bohai_forcing.csv。历史 worktree 固定 99aaaec4fee5c34b41f60ef784875830dbf44a1a。按 Phase 2 的 README 执行 prepare.py 建立 phase2_fields.npz 及 daily.csv。下列命令使用可信专用空缓存 /tmp/p3。网络步骤会产生数 GB 传输，部分原 URL 可能已变化。下载程序会复用已有文件，历史日样本解码后移除本次临时整球文件。日志追加，复算前保留原日志独立副本。无需重跑目标发现脚本 targets.py 和 zurls.py，所用 URL 已存入 configs。

```bash
export H=/tmp/h
cd "$D"
python scripts/download.py configs/sources.json configs/extra.json configs/more.json configs/marine.json configs/zarr.json configs/depth.json configs/stations.json
python scripts/history.py
for job in inherit environment delay monthly extremes anchors direct budgets sensitivity zones spatial summary_tables replay figures report
do
  python "scripts/$job.py" || exit 1
done
```

运行记录使用 logs/downloads.jsonl 的时间、大小与 SHA 核对原响应，失败 URL 不代表所有端点都不可达。CC 授权等细节应向产品提供方复核。空间计算按季节与折次以 651 格矩阵乘积和配对分箱，未形成全时空稠密矩阵。树随机种子 20261010，主要分块 3103，订正早期 1031，月内 35210+年+5×月，平台重抽 30231、9503，功效 421+块长。另见 logs/training.csv。图注与输入表参照 figures/captions.csv，大写表在本目录，其余在 logs，图 17 读相邻 Phase 1。

## 前瞻记录程序

冻结摘要 73fe1dc6ea1f8d91f6e5dfc76088d9e74d204147868c55d3f8312dd166e424cb。scripts/freeze.py 记录设计生成方法，拒绝覆盖，常规复算不要调用。scripts/replay.py 仅做真实历史截断。未开通定时任务，未收集未来记录。

在公开协议后由操作员保存 NOAA 逐版响应和独立可验证时间戳。按 Phase 1 相同掩膜创建本地 state.npz，包含 d（2010-01-01 连续至发布日减 16 日）、v（天×651 的 float32 摄氏值）、lat 和 lon（与 Phase 2 一致的向量）。receipt.json 需含 received_utc（UTC 偏移为零的 ISO 时间）、state_sha256、version（OISST v2.1 final）、release_evidence（可核验归档凭据引用）、protocol_sha256。发布时执行以下命令。

```bash
python scripts/prospective.py state.npz receipt.json /path/to/private-issue-archive
```

程序读取 UTC 系统时间并检查窗口、训练数据和格序摘要、工作树、输入时间、凭据及版本。计算两份预测，独占写入同日 NPZ，打印文件摘要。需在目标日前独立封存摘要和输入清单。程序无法自行认证系统时钟、外部凭据或防止管理员删除本地文件。缺外部凭据、缺报、版本变更均登记并排除，绝不回填。协议仅为预先冻结的设计，尚未获得第三方登记或真实前瞻证据。
