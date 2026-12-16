"""Join each archived inferential result to its paired recomputation."""

from core import *


def load(k):
    return pd.read_csv(L / (k + ".csv"))


def old(name):
    return pd.read_csv(P / (name + ".csv"))


checks = []


def compare(key, orig, new, keys, cols):
    both = orig.merge(
        new[keys + cols], on=keys, suffixes=["", "_new"], validate="one_to_one"
    )
    assert len(both) == len(orig) == len(new), (key, len(both), len(orig), len(new))
    for i, r in both.iterrows():
        for k in cols:
            checks.append(
                [
                    key,
                    "|".join(str(r[j]) for j in keys),
                    k,
                    r[k],
                    r[k + "_new"],
                    r[k + "_new"] - r[k],
                ]
            )


ci = ["skill_ci_lower", "skill_ci_upper"]
block = "bootstrap_block_days"
ids = ["horizon_days", "model", block]
compare(
    "validation/block_sensitivity",
    old("validation/block_sensitivity"),
    load("frozen_ci"),
    ids,
    ci,
)
x = load("sat_intervals").rename(columns={"passage": "pass", "h": "horizon_days"})
x["model"] = [
    f["selected_methods"][str(h)] if k == "frozen_selected_projection" else "raw_grid_persistence"
    for h, k in zip(x.horizon_days, x.model)
]
compare(
    "independent/block_sensitivity",
    old("independent/block_sensitivity"),
    x,
    ["pass"] + ids,
    ci,
)
for name in [
    "descriptive_intervals",
    "decay_reference_intervals",
    "external_decay_intervals",
]:
    a = load(name)
    orig = old("anomaly_transfer/results/" + name)
    keys = [
        k for k in orig.columns if k not in ci + ["bootstrap_replicates_valid", "skill"]
    ]
    x = a[keys].copy()
    x["skill"] = a.new_skill
    x[ci[0]] = a.new_lo
    x[ci[1]] = a.new_hi
    compare("anomaly_transfer/results/" + name, orig, x, keys, ci + ["skill"])
s = load("spatial_ci")
compare(
    "submission/results/spatial_intervals",
    old("submission/results/spatial_intervals"),
    s.assign(skill_ci_lower=s.new_skill_ci_lower, skill_ci_upper=s.new_skill_ci_upper),
    ["period", "target", "horizon_days", "baseline", block],
    ci,
)
compare(
    "results/block_sensitivity",
    old("results/block_sensitivity"),
    load("fold_block_sensitivity").assign(
        **{k: load("fold_block_sensitivity")[k + "_new"] for k in ci}
    ),
    ["domain", "fold"] + ids,
    ci,
)
for stage in [
    "submission",
    "confirmation",
    "process_transfer",
    "destination_validation",
]:
    key = (
        stage
        + "/results/"
        + ("forcing_inference" if stage == "process_transfer" else "primary_inference")
    )
    orig = old(key)
    keys = ids.copy()
    if stage == "process_transfer":
        x = load("forcing")
        keys = ["domain", "fitting", "family", "group", "horizon_days", block]
    elif stage == "submission":
        x = load("inference2026")
        x["target"] = np.where(
            x.model == "regional", "regional_OISST_2026", "matched_AMSR2_night_2026"
        )
        keys = ["target", "horizon_days", block]
    else:
        x = load("inference2023")
        x = x[x.domain == ("source" if stage == "confirmation" else "east")]
        if stage == "destination_validation":
            keys = keys + ["baseline"]
    x = x.rename(
        columns={
            "h": "horizon_days",
            "base": "baseline",
            "holm": next(k for k in orig if k.startswith("p_holm")),
        }
    )
    compare(
        key,
        orig,
        x,
        keys,
        ci
        + [
            "mean_loss_advantage",
            "loss_advantage_ci_lower",
            "loss_advantage_ci_upper",
            "p_bootstrap_two_sided",
            next(k for k in orig if k.startswith("p_holm")),
        ],
    )
t = pd.DataFrame(checks, columns="source key metric archived audit delta".split())
t.to_csv(L / "inference_comparison.csv", index=False)
print(t.groupby("source").delta.agg(["size", lambda a: max(abs(a))]))
for k, g in t[t.metric.str.startswith("p_holm")].groupby("source"):
    print(k, sum((g.archived < 0.05) != (g.audit < 0.05)), max(abs(g.delta)))
