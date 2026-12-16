from core import *
import re


def load(k):
    return pd.read_csv(L / (k + ".csv"))


lines = (
    next((A.parents[1] / "paper").glob("*.txt"))
    .read_text()
    .replace("−", "-")
    .splitlines()
)
rows = []


def add(loc, name, old, new, data, code, status=None, note=""):
    delta = ""
    if isinstance(new, (float, int, np.number)):
        digits = len(str(old).partition(".")[2])
        delta = float(new) - float(old)
        status = status or (
            "VERIFIED"
            if abs(delta) <= 0.5 * 10**-digits + 1e-12
            else "PARTIALLY_VERIFIED"
        )
    rows.append(
        [
            f"C{len(rows)+1:04}",
            loc,
            str(old),
            "logs/" + data,
            code,
            new,
            delta,
            status,
            name + (" | " + note if note else ""),
        ]
    )


def table(number, start, num, labels, vals, data, code):
    for j in range(num):
        no = start + j
        line = " ".join(lines[no - 1].split())
        vals0 = re.findall(r"-?\d+(?:\.\d+)?", line)[-len(labels) :]
        new = vals(j, line)
        for label, a, b in zip(labels, vals0, new, strict=True):
            add(f"Table {number} L{no}", label, a, b, data, code, note=line)


def first(x, **kw):
    for k, v in kw.items():
        x = x[x[k] == v]
    assert len(x) == 1, (kw, len(x))
    return x.iloc[0]


hs = [1, 7, 30]
periods = ["2023-2025", "2026-Jan-Aug"]
models = [
    "eof_ar_increments",
    "eof_extra_trees",
    "eof_var_ridge",
    "frozen_anomaly_projection",
    "frozen_selected_projection",
    "grid_anomaly_persistence",
    "grid_raw_persistence",
]
ar, tree, var, fp, sel, gp, raw = models
frozen = load("frozen")
grid = load("grid")
b = load("buoys")
t = load("transfer")
e = load("sat2026")
hist = load("sat2023")
inf = load("inference2023")


def sat(h, k, df=e, domain="source", ps="descending"):
    return first(df, h=h, model=k, domain=domain, passage=ps)


def skill(x, y):
    return 100 * (1 - x / y)


def reg(h):
    return first(frozen, horizon_days=h, model=f["selected_methods"][str(h)])


for i, h in enumerate(hs):
    add(
        "Abstract; §4.1",
        f"{h} d 区域改善 %",
        ["21.1", "2.4", "-16.2"][i],
        100 * reg(h).rmse_skill_vs_persistence,
        "frozen.csv",
        "core.py",
    )
    ci = first(load("frozen_ci"), horizon_days=h, bootstrap_block_days=30)
    for k, r in enumerate([ci.skill_ci_lower, ci.skill_ci_upper]):
        add(
            "§4.1",
            f'{h} d 原始95% CI % {["low","high"][k]}',
            [["14.5", "27.3"], ["-13.0", "16.6"], ["-41.3", "4.1"]][i][k],
            100 * r,
            "frozen_ci.csv",
            "core.py",
        )


def tab1(i, line):
    h = hs[i]
    x = sat(h, sel)
    return [
        reg(h).rmse,
        100 * reg(h).rmse_skill_vs_persistence,
        x.rmse,
        skill(x.rmse, sat(h, fp).rmse),
        x.n,
    ]


table(
    1,
    449,
    3,
    ["regional °C", "regional %", "AMSR2 °C", "AMSR2 %", "days"],
    tab1,
    "frozen.csv + logs/sat2026.csv",
    "core.py + external.py",
)


def tab2(i, line):
    def g(k):
        return first(grid, period=periods[i // 9], horizon_days=hs[i // 3 % 3], model=k)

    x = g([ar, sel, gp][i % 3])
    return [x.rmse, 1 - x.rmse / g(gp).rmse, x.n_days]


table(2, 539, 18, ["RMSE °C", "fraction", "days"], tab2, "grid.csv", "core.py")


def tab3(i, line):
    x = sat(hs[i], sel)
    return [x.analysis, x.discrepancy, x.interaction, x.rmse**2]


table(
    3,
    582,
    3,
    ["OISST MSE", "gap MSE", "interaction", "AMSR2 MSE"],
    tab3,
    "sat2026.csv",
    "external.py",
)


def tab4(i, line):
    h = hs[i // 2]
    x = sat(h, [ar, sel][i % 2])
    a = sat(h, fp)
    u = a.analysis - x.analysis
    v = a.rmse**2 - x.rmse**2
    return [u, v, a.interaction - x.interaction]


table(
    4,
    658,
    6,
    ["D_O °C²", "D_A °C²", "perturbation °C²"],
    tab4,
    "sat2026.csv",
    "external.py",
)


def tab5(i, line):
    h = hs[i // 3]
    k = models[i % 3]
    x = sat(h, k, hist)
    r = first(inf, domain="source", model=k, h=h, bootstrap_block_days=60)
    return [
        x.rmse,
        skill(x.rmse, sat(h, gp, hist).rmse),
        100 * r.skill_ci_lower,
        100 * r.skill_ci_upper,
        r.holm,
    ]


table(
    5,
    961,
    9,
    ["RMSE °C", "skill %", "CI low %", "CI high %", "Holm p"],
    tab5,
    "sat2023.csv + logs/inference2023.csv",
    "external.py",
)


def tab6(i, line):
    def g(k):
        return first(b, domain="source", h=hs[i // 7], passage="nighttime", model=k)

    x = g(models[i % 7])
    return [x.n, x.rmse, x.bias, skill(x.rmse, g(gp).rmse)]


table(
    6,
    986,
    21,
    ["days", "RMSE °C", "bias °C", "skill %"],
    tab6,
    "buoys.csv",
    "external.py",
)


def v(k, h, p=0):
    return first(t, period=periods[p], name=k, h=h).rmse


def tab7(i, line):
    h = hs[i % 3]
    family = line.split()[0]
    a = [
        v("process_raw_" + family + "_" + k, h) for k in ["source", "transfer", "local"]
    ] + [v("persistence", h)]
    return a + [skill(a[1], a[3])]


table(
    7,
    1058,
    6,
    ["source", "transfer", "local", "AP", "skill %"],
    tab7,
    "transfer.csv",
    "transfer.py",
)


def tab8(i, line):
    h = hs[i % 3]
    family = line.split()[0]
    return [
        v("anomaly_" + k + "_" + family + "_transfer", h)
        for k in ["raw", "seasonal_anomaly"]
    ] + [v(k, h) for k in ["local_ar1", "source_ar1"]]


table(
    8,
    1244,
    6,
    ["raw", "anomaly", "local AR1", "source AR1"],
    tab8,
    "transfer.csv",
    "transfer.py",
)


def tab9(i, line):
    return [
        sat(hs[i % 3], k, hist, "east").rmse
        for k in [
            "anomaly_" + line.split()[1],
            "projected_source_ar1",
            "grid_source_ar1",
            "grid_climatology",
        ]
    ]


table(
    9,
    1280,
    6,
    ["model", "projected", "grid AR1", "grid climate"],
    tab9,
    "sat2023.csv",
    "external.py",
)
for k, a in [
    ("all", "0.26"),
    ("JJA", "-10.00"),
    ("2023", "6.38"),
    ("2024", "7.52"),
    ("2025", "8.73"),
]:
    base = ar if k in ("all", "JJA") else gp
    add(
        "§4.5 Fig 5",
        f"ExtraTrees vs {base} {k} %",
        a,
        first(load("direct"), period=k, baseline=base).skill,
        "direct.csv",
        "external.py",
    )
for block, values in [
    (30, ["4.33", "10.79", "0.0090"]),
    (60, ["3.96", "11.10", "0.0180"]),
]:
    z = first(inf, h=30, model=tree, bootstrap_block_days=block)
    for k, a, new in zip(
        ["low %", "high %", "Holm p"],
        values,
        [z.skill_ci_lower * 100, z.skill_ci_upper * 100, z.holm],
    ):
        add(
            "§4.5",
            f"Tree 30d {block}-block {k}",
            a,
            new,
            "inference2023.csv",
            "external.py",
        )
for domain, n, nt, w in [
    ("source", 1002, 209210, "35.2"),
    ("east", 896, 113190, "59.1"),
]:
    g = load("coverage2023")
    g = g[(g.domain == domain) & (g.passage == "descending")]
    for k, a, new in [
        ("days", n, (g.n >= 20).sum()),
        ("pairs", nt, g.n[g.n >= 20].sum()),
        ("weight median %", w, 100 * (g.weight.median() if domain=="source" else g.loc[g.n>=20,"weight"].median())),
    ]:
        add(
            "§2.4/4.9",
            domain + " " + k,
            a,
            new,
            "coverage2023.csv",
            "external.py",
            note="source median includes unscored dates; east uses scored only",
        )
for k, a in [
    ("anomaly_seasonal_anomaly_ridge_transfer", "0.9179"),
    ("anomaly_seasonal_anomaly_trees_transfer", "0.8255"),
    ("local_ar1", "0.8028"),
    ("source_ar1", "0.8448"),
    ("climate", "0.7356"),
]:
    add("§4.8", k + " 2026 30d °C", a, v(k, 30, 1), "transfer.csv", "transfer.py")
for k, a in [
    ("anomaly_ridge", "1.4678"),
    ("anomaly_trees", "1.4827"),
    ("grid_source_ar1", "1.2113"),
]:
    add(
        "§4.9",
        k + " east buoy °C",
        a,
        first(b, domain="east", passage="nighttime", h=30, model=k).rmse,
        "buoys.csv",
        "external.py",
    )
for p, delay, ref, key, old in [
    (0, 0, "ap", "rmse", "0.1428"),
    (0, 16, "ap", "rmse", "0.7366"),
    (0, 0, "ap", "skill", "5.11"),
    (0, 16, "ap", "skill", "12.57"),
    (0, 0, "ar1", "skill", "5.14"),
    (0, 16, "ar1", "skill", "-1.19"),
    (1, 0, "ar1", "rmse", "0.1361"),
    (1, 16, "ar1", "rmse", "0.6897"),
    (1, 0, "ar1", "skill", "6.01"),
    (1, 16, "ar1", "skill", "-1.31"),
] + [
    (0, 16, "ar1", k, a)
    for k, a in zip(
        ["lower30", "upper30", "lower60", "upper60"], ["-4.91", "2.69", "-4.55", "2.55"]
    )
]:
    x = first(load("age"), period=periods[p], h=1, delay=delay, reference=ref)
    add(
        "§5.6",
        f"{periods[p]} L={delay} {ref} {key}",
        old,
        x[key],
        "age.csv",
        "transfer.py",
        "PARTIALLY_VERIFIED",
        "pilot source missing; independently reconstructed",
    )
a = load("ED1").query("km==100 and mu==.1 and `pass`=='descending'").iloc[0]
z = load("ED2").query("phi==.85 and rho==.25 and w==.5").iloc[0]
u = load("ED3").query("k==30 and sigma==2 and `shift`==0").set_index("rule")
for j, k, old, new in [
    (1, "analytic", "27.75", a.analytic),
    (1, "MC", "27.18", a.mc),
    (2, "negative", "88.93", z.negative),
    (2, "flip", "71.03", z.flip),
    (3, "fixed overall", "93.93", u.loc["fixed", "overall"]),
    (3, "fixed JJA", "80.97", u.loc["fixed", "summer"]),
    (3, "oracle JJA", "93.36", u.loc["scale", "summer"]),
]:
    add(
        f"ED{j}",
        k + " %",
        old,
        new * 100,
        f"ED{j}.csv",
        "simulate.py",
        "SIMULATION_ONLY",
        "independent implementation",
    )
for key, val in [("above", 36), ("below", 5), ("longest", 14)]:
    add(
        "Fig 4d",
        key,
        val,
        first(
            load("intervals"),
            h=30,
            model="ar_harmonic_trend",
            period="2023-2025",
            season="JJA",
        )[key],
        "intervals.csv",
        "diagnostics.py",
    )
add(
    "Fig 4b,c",
    "7d baseline",
    "raw persistence",
    "anomaly persistence",
    "intervals.csv",
    "99aaaec src/validation.py:174",
    "INCONSISTENT",
    "caption conflicts with frozen model",
)
add(
    "§2.2",
    "historical vintages",
    "not reconstructed",
    "",
    "history.tsv",
    "none",
    "MISSING_ASSETS",
    "no operational claim",
)
add(
    "§4.10",
    "exact archived tree structures",
    "historical repeats",
    "",
    "checksums.csv",
    "99aaaec docs/audit_2026-11-06/numerics",
    "MISSING_ASSETS",
    "missing locked tree bytes",
)
add(
    "§2.4",
    "ICOADS matched records",
    24,
    24 if (L / "trace.txt").read_text().strip().endswith("44 24 24") else np.nan,
    "trace.txt",
    "trace.py",
    note="not proof of OISST assimilation",
)
# Additional manuscript prose and diagnostics are appended below.
for h, old, before, after in zip(
    hs,
    ["0.1213", "0.5762", "0.7476"],
    ["1.8457", "2.0174", "2.1396"],
    ["0.47", "0.95", "1.34"],
):
    x = sat(h, sel, ps="ascending")
    base = sat(h, fp, ps="ascending")
    for label, a, val in [
        ("RMSE °C", before, x.rmse),
        ("skill %", after, skill(x.rmse, base.rmse)),
    ]:
        add("§4.1", f"afternoon {h}d {label}", a, val, "sat2026.csv", "external.py")
    add(
        "§4.2",
        f"EOF–AR AMSR2 {h}d °C",
        ["2.1052", "2.1852", "2.1923"][hs.index(h)],
        sat(h, ar).rmse,
        "sat2026.csv",
        "external.py",
    )
    add(
        "§4.3",
        f"discrepancy / MSE {h}d %",
        ["98.0", "88.1", "78.8"][hs.index(h)],
        100 * sat(h, sel).discrepancy / sat(h, sel).rmse ** 2,
        "sat2026.csv",
        "external.py",
    )
for k, old in [("ar_harmonic_trend", "4.4802"), ("persistence", "3.6009")]:
    z = first(load("intervals"), model=k, h=7, season="JJA", period="2026")
    add(
        "§4.4",
        k + " 7d JJA interval score",
        old,
        z.score,
        "intervals.csv",
        "diagnostics.py",
    )
    if k != "persistence":
        add(
            "§4.4",
            "JJA coverage %",
            "87.0",
            100 * z.coverage,
            "intervals.csv",
            "diagnostics.py",
        )
for name, n, nt, total in [("source", 1036, 124481, 25), ("east", 1051, 43889, 29)]:
    z = first(
        b,
        domain=name,
        h=1,
        passage="nighttime",
        model=tree if name == "source" else "anomaly_ridge",
    )
    for key, old, val in [("days", n, z.n), ("records", nt, z.records)]:
        add("§4.6/4.9", name + " buoy " + key, old, val, "buoys.csv", "external.py")
for period, old in zip(periods, ["2.0866", "2.3432"]):
    x = first(
        load("external_decay_intervals"),
        period=period,
        target="AMSR2_night",
        family="trees",
        group="sst",
        horizon_days=30,
        bootstrap_block_days=30,
    )
    add(
        "§4.8",
        period + " anomaly tree projection °C",
        old,
        x.rmse,
        "external_decay_intervals.csv",
        "expanded.py",
    )
g = load("forcing").query("domain=='yellow_bohai' and bootstrap_block_days==60")
for label, old, val in [
    ("positive", 4, sum(g.rmse_skill > 0)),
    ("min %", "-2.43", g.rmse_skill.min() * 100),
    ("max %", "1.34", g.rmse_skill.max() * 100),
]:
    add("§4.7", label, old, val, "forcing.csv", "forcing.py")
for k, z in load("inference_comparison").iterrows():
    if z.source == "results/block_sensitivity":
        continue
    # Historical supporting tables have no common printed precision.
    add(
        "Support 99aaaec paper/" + z.source + ".csv",
        z.key + " " + z.metric,
        z.archived,
        z.audit,
        "inference_comparison.csv",
        "inference.py",
        "VERIFIED" if abs(z.delta) <= 1e-10 else "PARTIALLY_VERIFIED",
        "compared with historical supporting data; not transcribed from December supplement",
    )
for i, r in load("intervals").query("period=='2026' and season=='all'").iterrows():
    a = first(
        pd.read_csv(P / "validation/metrics.csv"), model=r.model, horizon_days=r.h
    )
    for label, old, new in [
        ("coverage", a.coverage_calibrated, r.coverage),
        ("width °C", a.width_calibrated_celsius, r.radius * 2),
    ]:
        add(
            "Support 99aaaec validation",
            f"{r.model} {r.h}d {label}",
            old,
            new,
            "intervals.csv",
            "diagnostics.py",
        )
for loc, key, old, new, status, path in [
    ("§2.1", "dates", 6087, int(load("sst").days.sum()), None, "sst.csv"),
    (
        "§3.2",
        "EOF variance %",
        "84.5",
        100
        * load_spatial(
            P / "submission/results/spatial_parameters.json"
        ).variance_fraction,
        "PARTIALLY_VERIFIED",
        "core.txt",
    ),
    (
        "§3.2",
        "selection RMSE",
        "0.8351",
        load("eof_selection").selection_rmse.min(),
        None,
        "eof_selection.csv",
    ),
    (
        "§4.3",
        "zero matches",
        302,
        int((load("night_cells").days == 0).sum()),
        None,
        "data.txt",
    ),
    (
        "§4.10",
        "regional tree maxima",
        "0.1313 / 0.00363",
        "see historical audit",
        "NOT_REPRODUCED",
        "checksums.csv",
    ),
    (
        "§4.10",
        "grid maxima",
        "0.0600 / 0.00134",
        "see historical audit",
        "NOT_REPRODUCED",
        "checksums.csv",
    ),
    (
        "§5.5",
        "operational feasibility",
        "pending",
        "no vintage data",
        "MISSING_ASSETS",
        "checksums.csv",
    ),
]:
    add(loc, key, old, new, path, "core.py / data_checks.py / inventory.py", status)
cells = load("night_cells")
for threshold, n, median, peak in [
    (1, 349, "1.63", "8.20"),
    (10, 333, "1.62", "5.04"),
    (30, 313, "1.68", "5.04"),
    (120, 307, "1.62", "5.04"),
]:
    x = cells.loc[cells.days >= threshold, "rms"]
    for label, old, value in [
        ("cells", n, len(x)), ("median °C", median, x.median()), ("max °C", peak, x.max())
    ]:
        add("Fig 3h", f"night ≥{threshold}d {label}", old, value,
            "night_cells.csv", "data_checks.py")
for rank, expected in enumerate([(122.625, 37.875, 4), (123.625, 35.375, 131)]):
    z = cells.nlargest(2, "rms").iloc[rank]
    for label, old in zip(["lon", "lat", "days"], expected):
        add("Fig 3", f"night RMS rank {rank+1} {label}", old, z[label],
            "night_cells.csv", "data_checks.py")
for ps, old in [("descending", "-0.7225"), ("ascending", "-0.8747")]:
    # Daily weighted O-A from the independent paired grid check.
    with_logs = re.findall(r"bias RMS ([-.0-9]+)", (L / "data.txt").read_text())
    add("§4.3 L573", ps + " OISST−AMSR2 °C", old,
        float(with_logs[int(ps == "descending")]), "data.txt", "data_checks.py")
full = grid.query("period == '2023-2025' and horizon_days == 30").set_index("model")
add("§4.5 L876", "full-grid OISST 30d tree skill %", "12.94",
    skill(full.loc[tree, "rmse"], full.loc[gp, "rmse"]), "grid.csv", "core.py")
add("§4.5 L876", "matched OISST 30d tree skill %", "14.71",
    skill(np.sqrt(sat(30, tree, hist).analysis), np.sqrt(sat(30, gp, hist).analysis)),
    "sat2023.csv", "external.py")
add("§4.10 L1377", "archived numerical probes (%)", "7.602–7.644",
    "different run, see logs/direct.csv", "checksums.csv", "99aaaec docs/audit_2026-11-06/numerics",
    "NOT_REPRODUCED", "original frozen trees and probe inputs unavailable")
df = pd.DataFrame(
    rows,
    columns="Claim_ID Manuscript_Location Reported_Value Source_Data Source_Code Reproduced_Value Difference Status Notes".split(),
)
assert df.Status.notna().all() and not df.Claim_ID.duplicated().any()
df.to_csv(A / "CLAIM_EVIDENCE_MATRIX.csv", index=False)
print(df.Status.value_counts())
print(
    df[df.Manuscript_Location.str.startswith("Table")]
    .groupby([df.Manuscript_Location.str.split().str[1], "Status"])
    .size()
)
