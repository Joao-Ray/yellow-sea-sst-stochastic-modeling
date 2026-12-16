# 复算与授权边界

基线 ba630a2，研究协议提交 4d7b5ae。仓库中 Phase 1–5 的文件不参与本次写入。Linux x86_64，Python 3.12.14。软件版本见 configs/environment.txt。源代码随机种子分别为 60918 用于已知真值及部分块抽样，72047 用于推断，94001 用于观测设计，41602 用于跨区训练与区间，平台重抽 9503。实际文件证据在 logs/inherited_inventory.csv、logs/download_manifest.csv、results/active_inputs.csv。新数据仅共享聚合和绘图资料。原始平台记录、NetCDF、Zarr、密钥和 private archive 均不上传。Copernicus 衍生信息依据对应服务许可并注明数据出处。

## 常规离线

在仓库根目录导出项目路径和单线程控制。新建 Python 环境并按 configs/requirements.txt 安装测试、模型和绘图依赖。提供 Pandoc、Poppler、pdfLaTeX 及 Noto Sans CJK 字体。已归档输入表生成英文论文、补充材料、中文报告与八组图，不需观测数据下载。

    export PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    phase=reproducibility/phase_06_scientific_breakthrough
    sha256sum -c "$phase/configs/PROTOCOL.sha256"
    python "$phase/scripts/figures.py"
    python "$phase/scripts/build_pdf.py"
    python -m pytest -q tests "$phase/tests/test_phase6.py"
    (cd "$phase" && sha256sum -c CHECKSUMS.sha256)

清单对随分支提交的初始发布内容计算。图或 PDF 重渲染后字体与文档工具版本可能改变字节。先核对原始包 SHA，再在副本运行。报告里的统计结果由可提交源表核验，而不是以 PDF 像素反推。Phase 6 测试与阶段回归测试分别保留日志。

## 完整研究运行

Phase 1–3 的重建说明生成黄渤海归档缓存。SST_SAMPLE 默认 /tmp/sst-samples，SST3_CACHE 默认 /tmp/p3，SST6_CACHE 指向本轮未入 Git 的工作区。样本、在地气象、共同场和 f30/f46 的哈希在 active_inputs.csv。平台重算从此前可信的 Phase 3 受控 pickle 输入，切勿载入不明来源的序列化对象。GLORYS、OSTIA 元数据和原块的 URL 继承 Phase 3 configs。连网失败情况及重新获取记录 P6 的专用 jsonl 日志，谨慎处理成本和权限。

    export PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    phase=reproducibility/phase_06_scientific_breakthrough
    python "$phase/scripts/acquire.py"
    python "$phase/scripts/followup_download.py"
    python "$phase/scripts/catalog_probe.py"
    python "$phase/scripts/references_probe.py"
    python "$phase/scripts/mooring_probe.py"
    python "$phase/scripts/climate_monthly.py"
    for job in anchors real simulation inference network cross_region extremes evidence empirical_diagram
    do
        python "$phase/scripts/$job.py" || exit 1
    done
    SST6_SHORT_CLIM=1 python "$phase/scripts/extremes.py"
    python "$phase/scripts/figures.py"
    python "$phase/scripts/build_pdf.py"

原始早期大区域年切片超时，逐月重新取得 228 份文件。实际恢复后采用 1991–2020，独立存档 2010–19 敏感性。绝对日期、深度、坐标与转换在脚本检查。若发现原生网格响应变动，不能借插值填入。已遇到最邻近索引未按元数据取值造成流速不符，修正后检查流速模逐项符合。ERA5 仅目录与旧阶段样本，使用 R1 的已有资料并披露闭合缺项。三轮模拟审稿和所有未完成项均有记录。复现实证潜在排序仍需要原始校准协议的独立真值、获授权的外部测量和前瞻时戳。

本次回归记录共 105 项通过、2 项跳过。仓库、Phase 3 和新增测试 71 项，Phase 1 为 18 项，Phase 4 为 10 项，Phase 5 为 6 项。Phase 1 的两项跳过分别由于历史逐版发行快照和原 PDF 缺失。Phase 2 的日配对统计、名次矩阵及核正定性另行检验通过。
