# 复现边界与运行说明

## 基线

云端 /workspace 初始未见项目文件。克隆 Joao-Ray/yellow-sea-sst-stochastic-modeling，核对远端 main=bb9c267、codex/phase2-reproducible-experiment=99aaaec。两条线在 a7773c6 后分开。本分支基于前者，计算导入后者的 src。历史分支的 README、文稿、旧图以及旧审计不自动等同于十二月版本。公开 Releases 接口返回空数组，见 logs/github_releases.json。仅审计 Git 可达对象，未取得作者原电脑、未提交文件及外部私有存储。

ASSET_INVENTORY 以路径和 Git blob 组合去重。27 次提交、两个顶端合计 525 条路径记录（20+505），历史共 654 个路径版本。60 行涉及跨路径相同内容，含投稿包重复图件，不能作为独立证据。唯一空文件为 render_review.log。逐 blob 核对 Git 对象散列并另算 SHA-256，试读 Python AST、JSON、Notebook、表格、PNG 及文本编码。Git blob OK 只表示通过相应结构检查。logs/history.tsv 保存提交时间；文件系统检出时间没有作为版本证据。logs/links.csv 的 12 行是未解析相对引用，含重复和有意留在本地的结果。logs/checksums.csv 对历史 paper 下检查表和可识别冻结映射得到 196 个匹配、374 条路径未随包分发、1 个冻结后变化；路径有重复，未逐一判为永久丢失。

主稿 paper/Yellow-Bohai-SST-Figure-Revision.txt 标记 28 页。logs/manuscript_index.csv 按页和段保留提取文本与数字词元（含页眉、图轴和参考文献，不作为验证结果）。99aaaec 英文稿已有 7.62%，不含本版的 0.7366、10.00% 和 ED1 种子；中文稿也没有该三年 7.62%。未发现 PDF、TeX、Word、冻结的 joblib/npz 或原始 NetCDF 在这两条 Git 历史中。声明 PDF SHA-256 为 bdda5877119b35b58b14412a4992ad9f55516d0108ce6d371fe7f1a5d6281472，无法验证。

## 运行与证据

在独立干净环境从本仓库根目录执行。仅对可信、自己产生的临时缓存运行。Python 3.12.14；核心计算依赖见 logs/environment.txt，历史 Mac 环境为 Python 3.11.16、ARM，见 99aaaec 的 docs/audit_2026-11-06/numerics/environment.json。首次区域、格点、迁移和延迟输出存 logs/alternate，使用 NumPy 2.3.5 和 sklearn 1.8.0；正式复跑切换到 2.1.3 与 1.7.2。图表、模拟、两套旧测试和下载亦曾使用 alternate 环境。线程与操作系统都可能影响树分裂。初次安装缺 pluggy 等依赖后补装重跑，未将依赖错误记作科研测试失败。

以下命令使用专用临时目录，保留独立检出。外部下载共数十 GB，URL 可能变动，运行前应复制本目录以保留本次日志。重新运行应从新的空缓存开始，所有下载日志按尝试追加。缓存不进入 Git。报告生成另用 WeasyPrint 70.0 和 Noto Sans CJK SC。需安装 curl、Git、Poppler 及支持中文的字体。

```bash
python -m pip install -r reproducibility/phase_01_audit/scripts/requirements.txt
git worktree add --detach /tmp/h 99aaaec4fee5c34b41f60ef784875830dbf44a1a
export H=/tmp/h OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/mpl
python -m pytest -q tests
(cd "$H" && python -m pytest -q tests)
cd reproducibility/phase_01_audit
export PYTHONPATH="$H:$PWD/scripts"
python scripts/inventory.py
python scripts/sources.py sample
python scripts/sources.py sst
python -c 'from sources import *; list(ThreadPoolExecutor(4).map(fetch, range(1819,1946)))'
python scripts/buoys.py
python scripts/rss.py
python scripts/trace.py >logs/trace.txt
python scripts/sources.py
python scripts/core.py
python scripts/selection.py
python scripts/data_checks.py >logs/data.txt
python scripts/check_manifest.py
python scripts/folds.py
python scripts/transfer.py
python scripts/forcing.py
python scripts/expanded.py
python scripts/external.py 2026 buoy 2023
python scripts/expanded.py external
python scripts/diagnostics.py
python scripts/endpoints.py
python scripts/rank.py
python scripts/inference.py
python scripts/simulate.py
python scripts/plots.py
python scripts/catalog.py
python scripts/claims.py
python scripts/env.py
python scripts/report.py
python -m pytest -v -rs scripts/test_offline.py scripts/test_audit.py
```

可单独执行 `python -m pytest -q scripts/test_offline.py`。它使用 logs/night_mse.csv 中本次重训的逐日加权 MSE（°C²，按 h 和模型分列），独立计算九项检验族及额外直接配对的双侧 p 与区间，并核对历史 138 项 Holm。仅需 NumPy、pandas、pytest。该步骤不重新训练或验证历史预测字节。

数字编号对应 DATA_MANIFEST 的 cache_id，不能自行改变顺序。RSS 按逐日完整响应裁切并删除临时全球副本，支持断点续取；iQuam 同理。本次还并发倒序取部分 RSS，下载失败按 logs/downloads.jsonl 的 i 使用 fetch 或重新运行对应裁切程序。首次脚本的初始大小限制触发 curl 63，后调整到 800 MB。iQuam 初次裁切 NPZ 属性顺序与历史不同，经 trace.py 重排并对数组逐一验证，36 份匹配。forcing_first.txt 记录第一次将强迫数据扩展到缺资料的 2026 而被日期守卫拒绝，按协议截回 2025。plots_first.txt 记录缺跨模块插图与目的地浮标点表；在临时目录提供历史投稿包关联图片和本次重建的日期/昼夜字段后，17 个 PNG 均由旧脚本重新生成。没有写回原 worktree。

## 判读

- 主分支 11 passed；历史分支 118 passed，有一次 NumPy 二进制尺寸警告，保留原日志。新增实测含离线复核共 18 passed、0 failed、2 skipped，跳过源 PDF 和历史发布快照。变异、拟合、度量、配对及图像解码证据在 logs/test_combined.txt，较早运行见 logs/tests.txt。测试通过不保证原字节相同或无所有类型泄漏。
- 主模型按 configs 与序列化参数计算。区域冻结和重拟合并列。EOF 重新选择后，用归档基底计算三年控制；树和 VAR 重新拟合且另行重做原候选选择，见 selection.txt。迁移按历史已选参数重估，未新增候选。区域、2026 外部、次级、三年、强迫/迁移、目的地的随机种子依次为 20261003、20261004、20261009、20261010、20261016、20261021；历史折为 42。延迟重建暂取 20261016 和 1999 次。ED1/2/3 分别 20261218、20261215、20261216，代码使用 default_rng，种子数值不证明执行日期。
- CLAIM_EVIDENCE_MATRIX 的 Difference 为复算减报告，百分数按百分点。正文与表格逐单元按最后一位半单位判定；支持表全精度区间另按 1e−10。VERIFIED 仅限独立数据回算到所示精度，包含计数及代数恒等式，并不认证历史模型文件。偏离印刷精度或实施细节不全者列 PARTIALLY_VERIFIED。结果层面冲突单列 INCONSISTENT。模拟一律 SIMULATION_ONLY。完整多指标差异见 logs，原稿支持表未提供时明确使用历史分支版本。
- 99aaaec 实验代码按模块对应 validation、publication、confirmation、insitu、process_transfer、anomaly_transfer、destination_validation。脚本中的 P 指向该提交 paper，L 指向本目录 logs。研究者可从相应 configs、paper/*/frozen_protocol.json 及 results/parameters.json 追踪设置。原始数据、平台 ID 行表、模型对象、密钥和作者私人路径均未打包。
