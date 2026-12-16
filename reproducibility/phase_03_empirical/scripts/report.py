"""Chinese reading edition. Rebuild offline after the frozen evidence tables."""

from pathlib import Path
import pandas as pd
from weasyprint import HTML

D = Path(__file__).resolve().parents[1]


def table(cols, rows):
    return pd.DataFrame(rows, columns=cols.split()).to_html(index=False, border=0)


def chart(i, cap):
    return f'<img src="figures/{i:02d}.png"><small>{cap}</small>'


p = []


def page(k, title, body):
    p.append(
        f"<section><header>黄渤海　 /　 SST 预测排名的统计稳定性　　 ·　　 {k}</header><h1>{title}</h1>{body}</section>"
    )


def read(f):
    return pd.read_csv(D / "logs" / (f + ".csv"))


x = read("hypotheses")
prod = (
    read("product")
    .query("era=='2023-25' and h==30")
    .pivot(index="product", columns="model", values="rmse")
)
page(
    "01　研究判断",
    "换一种海温观测，还能选出赢家吗？",
    f"""
<div><b>主要结论</b>　夜间 AMSR2 上，30 日 ExtraTrees 的 RMSE 比 EOF-AR 低 0.0046°C。对 1,002 个评分日作配对推断后，尚无法判定两者谁更好，也无法证明等效。多源约束缩小了识别区间，但没有给出稳健赢家。</div>
<h2>同一预测对，四种验证条件</h2>
<p>2023–2025 年开发数据。D = MSE(EOF-AR) − MSE(ExtraTrees)，正值有利于树模型。日内按有效面积归一，日期等权。全域包含 1,096 日，其余三行取夜间共同支持。</p>
{table('验证条件 Tree_RMSE_°C EOF_RMSE_°C D_°C²',[[lab,f'{prod.loc[k,"Tree"]:.4f}',f'{prod.loc[k,"EOF"]:.4f}',f'{prod.loc[k,"EOF"]**2-prod.loc[k,"Tree"]**2:+.4f}'] for k,lab in zip(['O_full','O_match','A','OSTIA'],['全域 OISST','共同 OISST','夜间 AMSR2','共同 OSTIA'])])}
{chart(6,'图 06　60 日循环块的边际 95% 区间。右图只覆盖 2026 年前八个月，季节构成不同。')}
<p>从全域到同格 OISST，优势减少约 0.034°C²。再保持日期、权重与空间支持不变，改用夜间微波产品，优势又减少 0.233°C²。验证对象的差别会影响比较。</p>
<small>Phase 3　内部实证报告　｜　全部时期均已查看　｜　无实时或独立真值声明</small>""",
)
page(
    "02　主要检验",
    "季节差异大于总体优势",
    f"""
<p>五个开发期统计量在本阶段主要计算前写入 e587e4f。共同使用 1,999 次日历循环块及 Holm 族校正。表中为逐项百分位区间。H2 无量纲，其余单位为 °C²。</p>
{table('预定统计量 估计 95%区间 Holm_p',[[k,f'{r.D:+.4f}',f'[{r.lo:+.4f}, {r.hi:+.4f}]',f'{r.holm:.4f}'] for k,r in zip(['H1　有向订正量','H2　缩减比例减 0.10','H3　冬季减夏季','H4　主要对总体优势','H5　延迟 16 日的变化'],x.itertuples())])}
{chart(15,'图 15　左图改变块长和重抽方法，右图按季节分层或按年留出。所有日历缺口均保留。')}
<h2>显著性、效应与功效分别解读</h2>
<p>夜间 30 日优势冬季 +0.450，夏季 −0.845。留出 2024 年后，总体优势变为 −0.098。H3 支持开发期的季节交互。H4 的 HAC 标准误 0.161，DM 双侧 p=0.912。等效界 ±0.10 的 TOST p=0.305，不能接受等效。</p>
<p>H1 仅支持固定早期订正量的有向变化。H2 是几何宽度命题。H5 的百分位区间与中心化双侧检验没有对偶关系，按预定检验保留未通过校正的结果。</p>""",
)
page(
    "03　识别与标定",
    "可判优的预算范围很窄",
    f"""
<p>以同一潜在温度场为目标。设产品间距 R=‖O−A‖，预测间距 G=‖EOF−Tree‖。等半径 r 的两个球首次相交于 R/2。平局半径是球交首次允许 D=0 的最小 r。主比较二者仅差约 0.0062°C。</p>
{table('共同支持 相容半径°C 平局半径°C',[['OISST、AMSR2','0.81568','0.82189'],['再加入 OSTIA','0.8405','0.8438']])}
{chart(7,'图 07　横轴为假设半径与 R 之比。共同球交的下界很快穿过零。外区间同时传播四个矩的抽样误差。')}
<p>在 0.55R 情景，共同球交比逐源区间再交缩窄 54.13%，仍跨过零。624 个情景中，78 个预算矛盾。其余 546 个加入抽样误差后全部无法判优。</p>
<div><b>留出平台否决了直接外推。</b>　iQuam 在 3 小时和 20 km 内有 17,483 条配对。早期差异的两个单侧上限合计 2.402°C，留出产品距离 3.066°C。二者不相容。Argo 近表严格配对为零，缺独立锚点。</div>
<small>球交宽度是条件几何结果。代理误差上限不具备确定性物理约束的含义。</small>""",
)
page(
    "04　换源与采样",
    "区域样本的反转从哪里来？",
    f"""
<p>2026 年 1–8 月区域选中模型与区域异常持续投影，区别于前页的格点比较。225 日同格优势从 −0.26136 变为 +0.07484°C²。令 g 为对照减选中预测。</p>
<div>ΔD = 2⟨g, O−A⟩ = 2 E(g) E(O−A) + 2 Cov(g,O−A)<br>　　 = +0.37497 − 0.03876 = +0.33621°C²</div>
<p>低、高覆盖两层等权后仍为 +0.34657。用 2017–19 训练期稀疏日或 2023–25 逐季平均差扣除后，余量分别为 +0.07727、+0.10804。两段都重抽时绝对缩减区间 [−0.0171,0.4296]。夜间优势区间跨零，仍是样本反转。</p>
{chart(1,'图 01　水深、冷层筛查与有效观测比例。冷层零日包含无法诊断区域。右图未施加全区 20 格门槛。')}
<p>开发期 288/651 格从未通过夜间筛查。全日历与评分日的有效面积中位数分别为 35.20% 和 37.65%。没有把永久缺测区域通过逆概率加权推广至整个海域。</p>
<p>冷层筛查要求夏季有底温和约 29.4 m 层低温证据。命中和其余合格区的夜间 D 均为负。观测分布与地理环境不同，不能确认水团导致模型差异。</p>""",
)
page(
    "05　环境与极端",
    "复杂核和更宽区间各有代价",
    f"""
<h2>空间交叉验证</h2>
<p>将产品差与树模型残差分季节留年、留海区和留经纬块，共 360 次拟合。在留年验证中，产品差的协方差预测 RMSE 从指数核的 0.251 降至混合核的 0.232°C²。混合核 72 次中有 71 次触及参数边界。冬季单指数的相关长度跨留年折为 71–92 km，夏季 199–426 km。</p>
<p>留年测试只有约 27% 的非对角格点对具有同时观测。保留简单核作描述基线，主要推断按整日向量抽样。产品差协方差混有取样及真实海温变化。</p>
{chart(14,'图 14　2022 年残差起始校准，2023 年 2 月 16 日起评估。虚线标示 95% 逐点目标，右图显示平均宽度。')}
<h2>冷事件和夏季覆盖不足</h2>
<p>30 日 Tree 全域固定区间总体覆盖 94.25%，夏季 87.69%，极端降温筛查组仅 63.27%。滚动与季节校准未修复夏季问题。取 14 日块最大误差，平均宽度由 4.71 增至 7.13°C，区间得分变差。</p>
<p>夜间暖、冷与其余格日的产品 RMS 差为 1.488、1.563、1.702°C。未见极端事件统一放大差异。事件标签来自 OISST 的十年短基准，冷事件夜间仅 88 个配对日。</p>""",
)
page(
    "06　验证设计",
    "归档延迟与真实发布仍有距离",
    f"""
{chart(11,'图 11　八模型同一最大输入日期 t−h−L，按五档延迟分别重建。气候态只用日期。')}
<p>当名义提前量为 30 日，延迟从 0 增至 16 日，夜间 Tree 的 RMSE 由 1.939 增至 2.047°C，EOF 由 1.944 增至 1.976°C。优劣点估计互换，H5 校正 p=0.107。目录抽查显示终版修改滞后可超 16 日，不能认定业务实时可得。</p>
<h2>前瞻协议已经冻结，尚无未来结果</h2>
<p>2027 年起首个合格发布日启动，UTC 18 时至 18 时 15 分前保存 30 日预测，要求归档终版截至发布日减 16 天。固定 1095 个日历日，缺报不补。少于 900 个有效目标只描述。单一主要检验，独立时间戳必需。</p>
<div>在 0.10°C² 的假设效应下，60 日块的三年近似检出率约 10%。该协议检验实施可行性。后续首先验证预算能否迁移，再模拟共享误差、极端尾部和选择性缺测。</div>
<small>核查范围　60 项测试通过。原 PDF、最终补充包、锁定树和最相近文献全文仍缺。方法优先权尚未确定。数据、统计表与复算入口见同目录 README.md。</small>""",
)
css = """@page{size:A4;margin:17mm 17mm 19mm;@bottom-left{content:'YELLOW–BOHAI SEA      /      EMPIRICAL STUDY      •      PHASE 03';font:8pt sans-serif;color:#446377}@bottom-right{content:counter(page)'   /   6';font:10pt sans-serif;color:#007561}}
body{font:10.5pt/1.63 'Noto Sans CJK SC';color:#153448;margin:0}header{border-top:3pt solid #00867e;padding-top:10pt;color:#00736a;font-weight:bold;letter-spacing:.8pt}section{break-after:page}section:last-child{break-after:auto}h1{font-size:21pt;margin:11pt 0 12pt;line-height:1.4}p{margin:8pt 0}h2{font-size:13pt;color:#00675f;margin:13pt 0 5pt}table{border-collapse:collapse;font-size:9.6pt;width:100%;margin:10pt 0}td,th{padding:4pt 6pt;border-bottom:1px solid #cad8d6;text-align:left}th{background:#164655;color:white}div{background:#edf6f3;border-left:3pt solid #00867e;padding:10pt 12pt;margin:10pt 0}b{color:#9b3f27}img{width:100%;margin:7pt 0}small{display:block;color:#456375;font-size:9pt;margin-bottom:11pt}"""
HTML(
    string='<html lang="zh-CN"><meta charset="utf-8"><title>黄渤海 SST 预测排名的统计稳定性</title><style>'
    + css
    + "</style>"
    + "".join(p)
    + "</html>",
    base_url=str(D),
).write_pdf(D / "FINAL_EMPIRICAL_REPORT.pdf")
