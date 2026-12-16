from core import *
from PIL import Image
import re

lines = next((A.parents[1] / "paper").glob("*.txt")).read_text().splitlines()
rows = []


def add(kind, no, line, domain, units, source, code, output, check, labels):
    page = sum(x.startswith("<PARSED TEXT FOR PAGE:") for x in lines[:line])
    assert lines[line - 1].startswith(kind + " " + str(no) + ".")
    path = A / "figures" / (output + ".png")
    if output:
        with Image.open(path) as im:
            size = str(im.size)
            im.verify()
    else:
        size = ""
    status = (
        "数值逐列比对，见矩阵"
        if kind == "Table"
        else (
            "历史绘图函数重跑，非十二月原图"
            if kind == "Figure"
            else "按文字独立实现，三图合并展示"
        )
    )
    rows.append(
        [
            kind + " " + str(no),
            page,
            line,
            domain,
            units,
            source,
            code,
            str(path.relative_to(A)) if output else "",
            size,
            status,
            check,
            labels,
            (
                "原PDF缺失，字体、色标、图例、星号和版面未目视核实"
                if output
                else "无图轴，原PDF排版未核"
            ),
        ]
    )


pub = "99aaaec src/evaluation/publication_report.py"
for i, (line, experiment, units, data, script, png, check, labels) in enumerate(
    [
        (
            520,
            "OISST / AMSR2 2026",
            "d, °C, %, °C²",
            "grid, frozen, sat2026",
            pub,
            "evaluation_scales",
            "T1/T2；末两列同掩膜，RMSE 相对量依赖分母",
            "四种空间支持；正值有利",
        ),
        (
            646,
            "OISST / AMSR2 2026",
            "d, °C²",
            "sat2026",
            pub,
            "loss_decomposition",
            "T3/T4；日损失恒等式",
            "Gap 与 Total 分色阶；保留 Cross 符号",
        ),
        (
            760,
            "OISST / AMSR2 2026",
            "°E, °N, d, °C",
            "data.txt; submission/results/product_grid",
            pub,
            "product_spatial_diagnostics",
            "302 格夜间零匹配；最大值 8.20 来自4天；10天门槛后5.04",
            "灰无匹配，白点1–9天；Natural Earth 底图文件缺失",
        ),
        (
            848,
            "OISST seasonal PI",
            "°C, %, d",
            "intervals",
            pub,
            "seasonal_diagnostics",
            "7d 对照标签冲突；30d 41次漏覆复现",
            "95%虚线；上下尾分开；冬季不全",
        ),
        (
            940,
            "AMSR2 2023–25",
            "d, %, °C, p",
            "direct, sat2023, inference2023",
            "99aaaec src/evaluation/confirmation_report.py",
            "primary_external_intervals",
            "T5；树对 EOF–AR 不属于九项族",
            "60d 逐项区间；粗体 Holm<0.05 仅a",
        ),
        (
            1125,
            "R1 ablation",
            "d, %, p",
            "forcing",
            "99aaaec src/evaluation/process_transfer_report.py",
            "past_forcing_ablation",
            "36项探索族，比较相同输入之外的增量",
            "灰30/彩60，粗体60d Holm<0.05",
        ),
        (
            1222,
            "ECS transfer",
            "d, °C, %",
            "transfer, decay_reference_intervals",
            "99aaaec src/evaluation/anomaly_transfer_report.py",
            "anomaly_transfer_controls",
            "T7/T8；目的地区域训练信息",
            "60d点区间对当地 AR(1)",
        ),
        (
            1343,
            "ECS instruments",
            "d, °C, %, p",
            "buoys, sat2023, inference2023",
            "99aaaec src/evaluation/destination_report.py",
            "destination_instrument_comparison",
            "T9；浮标支持另计，投影和逐格衰减不同",
            "灰30/彩60；18项族；60d Holm",
        ),
    ],
    1,
):
    add("Figure", i, line, experiment, units, data, script, png, check, labels)
for i, (line, experiment, units, data, code, check) in enumerate(
    [
        (
            441,
            "regional & night",
            "d °C %",
            "frozen sat2026",
            "core external",
            "区域243，夜间225",
        ),
        (535, "full grid", "d °C fraction", "grid", "core", "技能为比例"),
        (578, "decomposition", "d °C²", "sat2026", "external", "有符号交互"),
        (
            653,
            "advantage",
            "d °C²",
            "sat2026",
            "external",
            "统一以区域异常持续投影为基准",
        ),
        (956, "night", "d °C % p", "inference2023 sat2023", "external", "60日九项族"),
        (982, "iQuam", "d °C %", "buoys", "external", "先平台日再等日"),
        (1050, "raw transfer", "d °C %", "transfer", "transfer", "窄网格，源尺度"),
        (
            1238,
            "normalized transfer",
            "d °C",
            "transfer",
            "transfer",
            "扩大网格，目的地训练季节态",
        ),
        (1274, "ECS night", "d °C", "sat2023", "external", "896日，同格比较"),
    ],
    1,
):
    add(
        "Table",
        i,
        line,
        experiment,
        units,
        data,
        code,
        "",
        check,
        "见原表头及 CLAIM_EVIDENCE_MATRIX",
    )
for i, (line, axes, detail) in enumerate(
    [
        (1706, "km μ %", "真实计数和合成高斯场；橙色为负值；指定弦距"),
        (1794, "ρ w φ %", "合成参考误差；菱形为期望过零；两类事件分开"),
        (1877, "day %", "合成重叠误差；虚线95%；Oracle只供机制对照"),
    ],
    1,
):
    add(
        "Extended Data Fig.",
        i,
        line,
        "simulation",
        axes,
        "ED" + str(i),
        "simulate.py",
        "synthetic",
        detail,
        "4000 次，未用于经验显著性",
    )
pd.DataFrame(
    rows,
    columns="Object Page Line Experiment Units Evidence Plot_or_analysis Regenerated PNG_size Status Check Encoding Visual_limit".split(),
).to_csv(A / "FIGURE_AUDIT.csv", index=False)
