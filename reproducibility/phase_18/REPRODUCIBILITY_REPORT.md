# 本地重放

研究分支 research/phase-18-robust-information-saturation，以 f5cb848 为父版本，新文件在 reproducibility/phase_18。旧工作树和协议未改。交付包为该子目录的副本，不含完整 Git 历史。Python 3.12.14，requirements.txt 继承前版，Tectonic 需已有字体缓存或可联网取 TeX 资源。先校验，再在副本运行。

    shasum -a 256 -c SHA256SUMS
    python -m pip install -r requirements.txt
    sh run.sh

不要以优化模式运行。主脚本按顺序重放两版核心证书、旧下界、前向核验、改间隔诊断、历史站表、压力试验和绘图。QA.py 调用 figures.py 并输出轴框检查。原始 NDBC 已含在内，无需获取新年份。PDF 时间、绘图 ID 与浮点末位可变。可选探索脚本为 explore.py、size.py、late.py。INVALID 文件只作失效记录，生成器写入 withdrawn.txt，不参与重放。

## 历史核查

- 对旧交付目录执行两份原 SHA256SUMS，hash16.log 为 110 项，hash17.log 为 41 项。覆盖清单列出的内容，不保证未列文件。历史打包文件非独立数据集。既有远端失败请求和原始数据生成环境未全面重建。
- 在副本执行 Phase 16 run.sh 所列九个 Python 入口，根目录 CSV 和 results/frontier.csv 逐字节一致。Phase 17 的 bounds、refine 对照旧脚本，audit、cert、verify、finalcert、forward、ocean、compare 及旧搜索 fine、find 分步运行。daily、lags、blocks 与归档相同。日志见 legacy、replay、replay17、oldsearch。图形源盘点与数值重算不等于逐行形式化代码验证。
- 父版本 16 的 run.log 记录早期查找旧 GLORYS 依赖失败，tex 日志有字体失败。17 的 first_wrong_offset.log 记录错误初值，README 记录无可用水温、404 和坐标产品请求失败。历史失败未删除。18 的 fetch.log 是并行 DNS 错误交错输出，随后六个 gzip 下载解压成功。曾发生绘图参数 pil_kwargs 不兼容，已改成仅 TIFF 使用。LaTeX 早期缺数学字体、引用换行语法和等宽字体问题留有日志。终版仅正文参考文献有 underfull 警告。
- 上界的前向浮点核对与反向整数核对共享模型和单调归约，不能排除共同建模错误。R1 只重跑了下界。未进行异机、独立研究组或生产传感器量化验证。审后 S6–S8、同步分析与更新图件未获第二轮评审。

附加校验可运行 python audit_values.py 核对源数据与协议哈希、风险取整及成本比值。pdfcheck.py 是单独的附加工具，需 pdfplumber 0.11.9。最初 PyMuPDF 的可选检测环境因 onnxruntime 超时未建成，未将它加入数值环境。校验命令和初次失败日志不表示洁净异机测试。

完整复跑在交付副本上执行 sh run.sh，退出码 0，见 integrated.log。比较原始清单、日表、滞后表、同步表、模拟压力表、物理与精度情景表以及八张 PNG。使用的是父工作区的解释器和原有依赖，没有改动该环境。历史父版本脚本 bounds.py、refine.py 在 16 和 17 中分别逐字节相同。
各比较文件均逐字节一致。
