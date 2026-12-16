from pathlib import Path
import pandas as pd
from weasyprint import HTML

A = Path(__file__).resolve().parents[1]
L = A / "logs"


def read(name):
    return pd.read_csv(L / (name + ".csv"))


def table(labels, rows):
    return (
        "<table><tr>"
        + "".join("<th>" + k + "</th>" for k in labels.split("|"))
        + "</tr>"
        + "".join(
            "<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows
        )
        + "</table>"
    )


def page(k, title, content):
    return (
        f"<section><aside>PHASE 01　 /　 {k}</aside><h1>{title}</h1>{content}</section>"
    )


css = """@page{size:A4;margin:19mm 18mm 19mm;@bottom-left{content:'YELLOW–BOHAI SEA    /    REPRODUCIBILITY AUDIT     •     2026.12.16';font:8pt sans-serif;color:#40616a}@bottom-right{content:counter(page)'   /   'counter(pages);font:9pt sans-serif;color:#40616a}}
body{font:10.6pt/1.72 'Noto Sans CJK SC';color:#17394b;margin:0}section{break-after:page}section:last-child{break-after:auto}aside{color:#06756d;letter-spacing:1.3pt;font-weight:bold;border-top:3pt solid;padding-top:10pt}h1{font-size:22pt;line-height:1.38;margin:12pt 0 15pt}h2{font-size:13pt;color:#05655f;margin:14pt 0 4pt}p{margin:5pt 0 9pt}table{width:100%;border-collapse:collapse;font-size:9.4pt;margin:10pt 0}td,th{text-align:left;padding:5pt;border-bottom:1px solid #c1d8d5}th{background:#154555;color:white}b{color:#91412d}div{background:#edf6f3;border-left:3pt solid #16786d;padding:10pt 12pt;margin:12pt 0}small{font-size:9pt;color:#466470}img{width:100%;margin:6pt 0}"""
r = read("frozen")
ci = read("frozen_ci")
sat = read("sat2026")
summary = []
for i, h in enumerate([1, 7, 30]):
    x = r.iloc[2 * i + 1]
    a = ci.iloc[2 * i]
    z = sat.query(
        "domain=='source' and passage=='descending' and h==@h and model=='frozen_selected_projection'"
    ).iloc[0]
    summary.append(
        [
            h,
            f"{x.rmse:.4f}",
            f"{100*x.rmse_skill_vs_persistence:+.3f}%",
            f"{100*a.skill_ci_lower:.1f} 至 {100*a.skill_ci_upper:.1f}%",
            f"{z.rmse:.4f}",
        ]
    )
matrix = pd.read_csv(A / "CLAIM_EVIDENCE_MATRIX.csv")
body = page(
    "01   /   结论",
    "黄渤海海表温度回顾预测<br>科研资产与可重复性审计",
    f"""
<small>Spatial aggregation and observation-source dependence in retrospective sea surface temperature prediction in the Yellow–Bohai Sea</small>
<div><b>审稿建议　大修后复核。</b> 区域一天改善和验证产品间的优势反转可以复算。前者受归档信息时间限制，后者依赖观测支持和参照模型。尚无充分依据推断实时提前量、潜在真值排名或树模型普遍优越。</div>
<h2>2026 年 1–8 月　从官方数据重建</h2>
{table('天|区域 RMSE|区域改善|95% 区间|夜间 RMSE',summary)}
<p>RMSE 单位为 °C。区域用 243 日和区域异常持续基准，区间取原 30 日分块方案。夜间列用 225 日、46,393 个配对格点日，基准和模型均投影到格点。两列 RMSE 不能当作同一验证对象的误差。</p>
<h2>审计范围与限制</h2>
<p>主稿为 bb9c267 中标明 28 页的十二月提取文本；99aaaec 提供旧实验、图件及冻结记录。审计追溯两分支 27 次提交、654 个文件路径版本。原 PDF、最终图层、历史发行快照以及锁定预测字节未取得。未对原件或发表状态作认证。</p>
<p>证据矩阵共 {len(matrix)} 行，含逐单元和支持表复算。核对粒度不同，不能以通过比例衡量科学可信度。状态解释和命令见 REPRODUCIBILITY_REPORT.md。</p>""",
)
body += page(
    "02   /   数据与时间",
    "相同分析日不等于相同可用信息",
    """
<h2>逐日数据链</h2>
<p>NOAA PSL 的 200 个月子集覆盖 2010 年初至 2026 年 8 月。按 0.25° 格点和首日海洋条件重建，6,087 日连续，黄渤海 651 格、北部东海 230 格，互不重叠。使用海格范围 −1.80 至 32.13°C。72 个早期文件保留旧版本元数据；重新写出的 NetCDF 字节均与历史裁切哈希不同。单日 NCEI 与 PSL 值相同，不能据此认证所有历史版本。</p>
<p>RSS AMSR2 v8.2 按 UTC 日、轨道、时间、温度和四项掩膜筛选。2026 年夜间有 302 个海格零匹配。最大产品 RMS 差 8.20°C 仅来自四天；要求至少十天后降为 5.04°C。三年有效权重中位数按全日历为 35.20%，仅取评分日为 37.65%。</p>
<p>iQuam 36 个月子集通过哈希核对。固定平台日的 24 条样本均能在 ICOADS 找到精度内的对应项，实际同化链仍未知。东海前三平台占总分权重 68.03%。128 份 R1 完整响应哈希匹配，但大气网格粗且有沿岸混合。</p>
<h2>起报时点审计</h2>
<div>o = d − h。代码限制 SST 日期 ≤ o，强迫日期 ≤ o − 1。业务可行性还要求每一版实际发布时间不晚于起报时刻。终版偏差订正的中心窗可触及 o + 7，不能由文件名排除未来观测。</div>
<p>2010–2019 拟合，2020–2021 选择，2022 校准区域区间。变异测试未发现所查冻结特征读取起点后的日期。主分支探索插值会受右端点影响，但完整固定格实验未使用这种补值。模型时间线见 LEAKAGE_AUDIT_REPORT.md。</p>""",
)
direct = read("direct")
inf = read("inference2023").query(
    "domain=='source' and h==30 and model=='eof_extra_trees'"
)
rows = [
    [
        int(x.bootstrap_block_days),
        f"{x.skill*100:.3f}%",
        f"[{x.skill_ci_lower*100:.2f}, {x.skill_ci_upper*100:.2f}]%",
        f"{x.holm:.4f}",
    ]
    for x in inf.itertuples()
]
body += page(
    "03   /   模型排名",
    "树模型的优势取决于对照",
    f"""
<p>2023–2025 年夜间 AMSR2 上，按历史 EOF 与选定参数重训 ExtraTrees。同格同日对格点异常持续模型的 30 天改善原报 7.62%。以下为本次重算，Holm 族仅包含三个空间模型各三个跨度。</p>
{table('块长（天）|改善|逐项 95% 区间|Holm p',rows)}
<img src="figures/direct_comparison.png">
<p>改用 EOF–AR，重算总体为 <b>{direct.skill.iloc[0]:+.3f}%</b>，夏季为 <b>{direct.skill.iloc[2]:+.3f}%</b>，原报 +0.26% 和 −10.00%。右图累加基准减树模型的逐日 MSE。直接配对的 60 天块区间为 −3.84% 至 +4.44%，删去 2024 年后改善为 −1.38%。上表 p 值不检验树对 EOF–AR。</p>
<h2>为何会反转</h2>
<p>D(Y) = E[(B − Y)² − (F − Y)²]。同一掩膜下 D(A) − D(O) = 2E[(B − F)(O − A)]。2026 夜间 30 天，冻结区域投影对其异常持续投影由 −0.2614 变为 +0.0748°C²，差 +0.3362°C²。此恒等式不能识别哪一方是真值。</p>""",
)
body += page(
    "04   /   推断与复现",
    "统计检验与数值敏感性",
    """
<h2>区间与多重检验</h2>
<p>逐格损失先按共同有效面积归一，再等日平均。七天和三十天区域配对损失差的滞后一天相关约 0.88、0.91。日历循环块保留块内重叠与共同缺测，不能消除季节变化。243 日只包含约四个 60 日块。</p>
<p>历史 6、9、36、18 项族分别按 30、60 日校正，138 个 Holm 值按旧原始 p 重算一致。重训后的损失和区间另列。2026 一天夜间次级检验的 30 日块 p 从 0.047 调到 0.235；其原 1,000 次区间跨零。不能选取更有利的重复次数或块长。</p>
<div>图 4b–c 的 raw persistence 标签与冻结算法冲突。夏季 7 天按相同校准法，异常持续的 interval score 为 3.6009°C，原始持续为 6.5073°C。稿中数值支持前者。30 天区域区间在三年中有 41 次漏覆，均在夏季。</div>
<h2>跨域与较强基准</h2>
<p>北部东海三年 30 天异常迁移的岭和树 RMSE 约 0.8419 与 0.8415°C，源系数 AR(1) 为 0.8390°C。归一化使用当地训练信息。黄渤海加入再分析的 12 项中 4 项点估计为正，未有正增益同时通过两种块长的 36 项校正。</p>
<p>原始树跨域 1.4542°C 对原报 1.4497°C，源区浮标树 1.2935°C 对 1.2917°C。延迟 16 天时岭绝对误差升至 0.7366°C，相对同龄 AR(1) 约 −1.22%。精确延迟区间与历史树训练字节仍需作者材料。</p>""",
)
body += page(
    "05   /   证据边界",
    "模拟复核和投稿前决策",
    """
<img src="figures/synthetic.png">
<small>独立实现，非十二月原图。每情景 4,000 次。ED1 使用实际有效日计数，损失场为合成数据；其余均为构造实验。</small>
<p>ED1 指定情景的解析概率 27.75%，模拟 27.30%。ED2 负优势比例 90.40%，相对模拟真值换号 71.95%，与原报 88.93% 和 71.03% 有差异。ED3 总覆盖 93.93%，夏季 80.97%，已知尺度时夏季 93.36%。这些概率不能外推为海区的真实反转率。</p>
<h2>下一阶段的优先顺序</h2>
<p><b>01　补证据。</b> 核对原 PDF、最终图表与冻结模型，保存逐日配对损失、掩膜、来源时间及预处理数组。分离实现差异和科学差异。</p>
<p><b>02　锁定对照。</b> 先在原字节上回放 EOF–AR 与树的直接配对，再用未见年份确认。逐季检验支持，比较格点 AR(1) 和气候态，保留负结果。</p>
<p><b>03　评估可识别性。</b> 逐格对审查共同观测数，优先估计已观察支持上的损失差。若协方差界过宽或留块失稳，收缩结论。潜在真值排名需另获参考误差约束。</p>
<small>交叉索引　ISSUE_TRACKER.csv · FIGURE_AUDIT.csv · PHASE_02_PLAN.md<br>核查基线　main bb9c267 　实验分支 99aaaec 　未修改历史科研结果</small>""",
)
HTML(
    string='<html lang="zh-CN"><meta charset="utf-8"><title>黄渤海 SST 科研资产审计</title><style>'
    + css
    + "</style>"
    + body
    + "</html>",
    base_url=str(A) + "/",
).write_pdf(A / "FINAL_AUDIT_REPORT.pdf")
