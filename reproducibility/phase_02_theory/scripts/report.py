"""Chinese research report. Figures and principal tables use the saved pilot outputs."""

from pathlib import Path
import pandas as pd
from weasyprint import HTML

B = Path(__file__).resolve().parents[1]


def read(k):
    return pd.read_csv(B / "logs" / (k + ".csv"))


p = read("pairs")
allp = p.query("group=='all'")
s = allp.query("era=='2026' and pair=='SelectedRegionalAP' and h==30").iloc[0]
r = read("rank").query("era=='2023-25' and h==30 and block==30 and product=='A'")


def table(columns, rows):
    return (
        "<table><tr>"
        + "".join("<th>" + k + "</th>" for k in columns.split("|"))
        + "</tr>"
        + "".join(
            "<tr>" + "".join("<td>" + str(y) + "</td>" for y in x) + "</tr>"
            for x in rows
        )
        + "</table>"
    )


def page(k, h, x):
    return f"<section><header>PHASE 02　 /　 {k}</header><h1>{h}</h1>{x}</section>"


css = """@page{size:A4;margin:18mm 18mm 20mm;@bottom-left{content:'YELLOW–BOHAI SEA     /     STATISTICAL STABILITY         •         2026.12.16';font:8pt sans-serif;color:#446377}@bottom-right{content:counter(page);font:10pt sans-serif;color:#006a66}}
body{font:10.6pt/1.68 "Noto Sans CJK SC";color:#17394b;margin:0}section{break-after:page}section:last-child{break-after:auto}header{border-top:3pt solid #00786d;padding-top:9pt;color:#00786d;font-weight:bold;letter-spacing:1pt}h1{font-size:21pt;line-height:1.33;margin:10pt 0 12pt}h2{font-size:13pt;color:#00675f;margin:12pt 0 5pt}p{margin:5pt 0 9pt}table{width:100%;border-collapse:collapse;font-size:9.3pt;margin:10pt 0}td,th{text-align:left;padding:4pt 5pt;border-bottom:1px solid #c1d8d5}th{background:#154555;color:white}b{color:#984326}div{background:#edf6f3;border-left:3pt solid #16786d;padding:10pt 12pt;margin:12pt 0}small{display:block;font-size:9pt;color:#496476}img{width:100%;margin:8pt 0}"""
body = page(
    "01　研究判断",
    "观测不确定性下的海温预报排名<br>哪些优势经得起验证来源改变？",
    f"""
<small>Statistical Stability of Sea Surface Temperature Forecast Rankings under Observational Uncertainty</small>
<div><b>核心判断</b>　可以确定两个产品在已观测样本上是否支持同一模型，也可以计算使平局成为可能的误差上限。两者都没有给出真实海温。当前证据不足以确定潜在真值上的赢家。</div>
<h2>共同格点上的平方损失差</h2>
{table('时期|候选与对照|天|OISST|AMSR2|逐日异号',[[x.era, '树与 EOF–AR' if x.pair=='TreeEOF' else '区域投影对照', x.h,f'{x.O:+.4f}',f'{x.A:+.4f}',f'{x.daily:.1%}'] for x in allp.sort_values(['era','h']).itertuples() if (x.era=='2023-25' and x.pair=='TreeEOF') or (x.era=='2026' and x.pair=='SelectedRegionalAP')])}
<small>单位 °C²。正值支持候选。2026 年比较局限于 1–8 月，候选为选中区域预测投影，对照为区域异常持续投影。两时期的模型对不同。</small>
<h2>读表时要区分的两件事</h2>
<p>三年七天预测的两个总体点估计异号，但夜间卫星区间包含零。三十天比较中，两产品整体均支持树的点估计，夏季却都支持 EOF–AR。单日异号比例与整段均值的符号是不同统计量。</p>
<p>审计继承 Phase 1 重建场，1,339 份卫星子集已核对历史哈希，12,024 个日损失重新验证。所有数据均已查看。原始锁定预测字节、十二月原 PDF 和逐版发布时间仍然缺失。结论限于回顾性探索。</p>""",
)
body += page(
    "02　可识别性",
    "两个产品对同一个目标施加约束",
    f"""
<p>令 g 为对照减候选的预测差，D 为对照减候选的 MSE。共同权重下，D(A) − D(O) = 2〈g, O − A〉。换号取决于差异的方向和原始间距。O 为 OISST，A 为夜间 AMSR2。</p>
<img src="figures/threshold.png">
<small>2026 年三十天案例。左图沿两产品间直线寻找平局。右图给出假设两者相对潜在目标均满足同一 RMS 误差上限时，潜在优势的精确范围。</small>
<h2>发生反转的原因</h2>
<p>平均差的乘积贡献 {s.mean_term:+.5f}°C²，中心化部分贡献 {s.centered:+.5f}°C²，合计 {s['shift']:+.5f}°C²。把验证目标从 O 向 A 线性移动 {s.tie_fraction:.2%} 时达到平局。差异的均值可能含足迹、时间和深度影响，不能直接当作仪器偏差。</p>
<div>共同误差上限小于 {s.r_min:.5f}°C 时约束冲突。达到 {s.r_tie:.5f}°C 时已能平局，超过后两个方向都可行。相容与平局门槛只差 {s.r_tie-s.r_min:.5f}°C。没有独立证据把真实误差约束在这样窄的范围。</div>
<h2>如何使用数学结果</h2>
<p>英文理论稿给出双产品精确端点、多产品最小半径对偶与四矩联合区间投影。18 组整体对比、两种块长和八档假设预算共 288 个情景。18 个发生约束冲突，270 个无法判优，无一排除零。这个结论只针对所用保守推断程序。</p>""",
)
body += page(
    "03　多模型",
    "排名第一的频率与名次区间",
    f"""
<img src="figures/ranks.png">
<small>三年三十天，30 日循环块，1,999 次。全体模型与两产品同步抽取，图内以百分数标示超过 0.5% 的名次质量。下表仅列夜间 AMSR2。</small>
{table('模型|首位频率|前三频率|期望名次|秩熵 nats|同时名次',[[x.model,f'{x.best:.1%}',f'{x.top3:.1%}',f'{x.expected:.2f}',f'{x.entropy:.3f}',f'{x.lower}–{x.upper}'] for x in r.sort_values('expected').itertuples()])}
<p>Tree 的首位频率高于 EOF，但期望名次略靠后。两者可能占据的名次大幅重叠。对固定时期、跨度、块长下两产品的 42 项配对同时校正，夜间 Tree 相对 EOF 的优势区间约 [−0.365, 0.401]°C²。</p>
<div>这些频率来自指定的重抽样机制。名次区间依赖联合近似有效。二者均不能充当某个模型最接近真实海温的后验概率。</div>""",
)
body += page(
    "04　协方差与模拟",
    "强依赖让名义覆盖率失去保障",
    """
<img src="figures/structure.png">
<small>左图为真实产品差异场的方向半变异。右图为合成高斯时空过程，80 日、8 个空间位置、空间尺度 5 个格距，1,200 次重复。</small>
<h2>实际海域的支持限制</h2>
<p>夏季 211,575 个异格对中有 153,887 对没有共同评分日，冬季有 151,624 对。对产品差、两种残差和损失差拟合 48 个候选协方差，全部通过正半定检查，16 个触及参数边界。冬季留年误差明显高于训练误差，不能把平滑核的外推当成已测得的真实误差协方差。</p>
<h2>小规模验证</h2>
<p>57 条数值记录中 35 条通过预设数值检查，22 条为诊断。80 组四维随机优化与闭式结果等检查的最大偏差低于 5×10⁻¹⁰。高斯与共同尺度 Student-t 的解析或积分结果通过蒙特卡洛检查。相同边际方差下，正态计算为 17.49%，标准化 t₃ 抽样约为 10.44%。</p>
<div>合成过程的时间相关系数为 0.95 时，短块 Bootstrap 的名义 95% 区间覆盖约 48%–50%。该反例排除了无条件覆盖保证。不能据它推断黄渤海实际覆盖率也等于 50%。</div>""",
)
body += page(
    "05　研究取舍",
    "保留两项有条件的研究贡献",
    """
<h2>01　共同误差预算与平局距离</h2>
<p>由已观测的产品距离、模型间距和各产品优势得到两个最小预算。第一个判断约束是否相容，第二个判断何时允许平局。凸对偶和球交几何已有研究，候选贡献限于预报比较中以可观测统计量表达的决策规则。</p>
<h2>02　联合矩区间向潜在优势投影</h2>
<p>先同时覆盖两个优势和两个平方距离，再对所有候选混合权重求共同外区间，允许输出无法区分。抽样覆盖与物理预算都需要额外证据。无法区分也不表示模型已证明等效。</p>
<div><b>原创性保留</b>　Buccheri、Renò 与 Vocalelli（2025）已研究 proxy reliability，并应用到 Niño 3.4 SST。此次核到该文摘要，尚缺全文逐式比较。不以首次提出排名概率、三个新指标或首次用于海温为论文贡献。</div>
<h2>下一阶段的决策门槛</h2>
<p>先核对最相近文献全文与旧预测，预注册独立年度、共同观测支持和外部误差预算。使用留出浮标、传感器时间深度与同化排除记录，分开检验平均产品差机制和季节交互。若误差范围过宽，保留产品条件下的比较与负结果。</p>
<h2>复核入口</h2>
<p>理论与证明见 MATHEMATICAL_FRAMEWORK.pdf。检索依据见 LITERATURE_MATRIX.csv。真实数据、模拟和推断方法分别见 EMPIRICAL_PILOT_REPORT.md、SIMULATION_VALIDATION.csv 和 STATISTICAL_ESTIMATION.md。六轮审查与实验停止规则见 THEORY_REVIEW_LOG.md 及 PHASE_03_PLAN.md。</p>
<small>Phase 1　cb12187　　历史计算　99aaaec　　手稿文本　bb9c267</small>""",
)
HTML(
    string='<html lang="zh-CN"><meta charset="utf-8"><title>海温预测排名的统计稳定性</title><style>'
    + css
    + "</style>"
    + body
    + "</html>",
    base_url=str(B) + "/",
).write_pdf(B / "FINAL_THEORY_REPORT.pdf")
