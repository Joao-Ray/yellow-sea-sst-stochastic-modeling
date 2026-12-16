from core import *
from src.models.process_transfer import fit_increment
from src.models.anomaly_transfer import design, decode, fit_climate
from src.anomaly_benchmarks import fit_decay
from functools import lru_cache

C = read(H / "configs/anomaly_transfer.json")
R = P / "anomaly_transfer/results"
param = read(R / "parameters.json")
q = np.load(cache / "cube.npz")
grid_values=q["v"]
d = pd.DatetimeIndex(q["d"])
names = ["yellow_bohai", "northern_ecs"]
s = [pd.Series(q[k], index=d) for k in ["s", "b"]]
w = [
    pd.read_csv(cache / (k + "_forcing.csv"), index_col=0, parse_dates=True)
    for k in names
]
c = [fit_climate(y, z, C["train_end"]) for y, z in zip(s, w)]
phi = [fit_decay(x.state(y), C["train_end"])[0] for x, y in zip(c, s)]


def generate():
    preds = {}
    for h in C["horizons"]:
        for rep in C["representations"]:
            for group in C["feature_groups"]:
                end = C["date_end" if group == "sst" else "forcing_end"]
                args = [
                    design(y.loc[:end], z, x, rep, h, group) for y, x, z in zip(s, c, w)
                ]
                for fam in ["ridge", "trees"]:
                    hp = param[f"{rep}__{fam}__{group}__h{h}__yellow_bohai"][
                        "hyperparameter"
                    ]
                    fits = [
                        fit_increment(
                            *a,
                            fam,
                            hp,
                            C["train_end"],
                            C["random_seed"],
                            C["tree_estimators"],
                        )
                        for a in args
                    ]
                    for i, j, method in [
                        (0, 0, "source_local"),
                        (1, 0, "source_transfer"),
                        (1, 1, "destination_local"),
                    ]:
                        pred = decode(fits[j].predict(*args[i][:2]), c[i], rep)
                        preds[method, rep, fam, group, h] = pred
    return preds


@lru_cache(maxsize=12)
def frequencies(n, block):
    rng = np.random.default_rng(C["random_seed"])
    starts = rng.integers(0, n, size=(1999, int(np.ceil(n / block))))
    ix = ((starts[:, :, None] + np.arange(block)) % n).reshape(1999, -1)[:, :n]
    return np.array([np.bincount(i, minlength=n) for i in ix], float)


def calculate(name, preds):
    old = pd.read_csv(R / (name + ".csv"))
    rows = []
    if name.startswith("external"):
        t = pd.concat(
            [
                pd.read_pickle(cache / ("daily" + period + ".pkl"))
                for period in ["2023", "2026"]
            ]
        )
        t = t[
            (t.domain == "source")
            & (t.passage == "descending")
            & (t.model == "grid_raw_persistence")
        ].set_index("date")
    for row in old.itertuples():
        h = row.horizon_days
        start, stop = C["test_periods"][row.period]
        ext = name.startswith("external")
        method = getattr(row, "fitting", "source_local" if ext else "source_transfer")
        i = int(method != "source_local")
        p = preds[
            method,
            getattr(row, "representation", "seasonal_anomaly"),
            row.family,
            row.group,
            h,
        ].loc[start:stop]
        ref = c[i].decode(
            c[i].state(s[i]).shift(h)
            * (1 if name == "descriptive_intervals" else phi[i] ** h)
        )
        if ext:
            a = t[t.h == h].sort_index().loc[start:stop]
            orig = s[i].shift(h).reindex(a.index)

            def loss(v):
                delta = v.reindex(a.index) - orig
                if row.target == "AMSR2_night":
                    return a.mse + 2 * a.bias * delta + delta**2
                # On the common mask, project the identical regional increment onto OISST origins.
                ix = d.get_indexer(a.index)
                means = []
                for j in ix:
                    diff = grid_values[j - h].astype(float) - grid_values[j]
                    means.append(diff @ weights[j])
                return a.analysis + 2 * np.array(means) * delta + delta**2

        else:

            def loss(v):
                return (v.loc[start:stop] - s[i].loc[start:stop]) ** 2

        a1, b1 = loss(p), loss(ref)
        assert a1.notna().all() and b1.notna().all()
        data = pd.concat([a1, b1], axis=1).asfreq("D").fillna(0).values
        sums = frequencies(len(data), row.bootstrap_block_days) @ data
        lo, hi = np.quantile(1 - np.sqrt(sums[:, 0] / sums[:, 1]), [0.025, 0.975])
        rows.append(
            [
                1 - np.sqrt(a1.mean() / b1.mean()),
                lo,
                hi,
                np.sqrt(a1.mean()),
                np.sqrt(b1.mean()),
            ]
        )
    new = pd.DataFrame(
        rows, columns=["new_skill", "new_lo", "new_hi", "rmse", "base_rmse"]
    )
    pd.concat([old, new], axis=1).to_csv(L / (name + ".csv"), index=False)
    print(
        name,
        len(old),
        abs(new.new_skill - old.skill).max(),
        abs(new.new_lo - old.skill_ci_lower).max(),
        abs(new.new_hi - old.skill_ci_upper).max(),
    )


if "external" in sys.argv:
    from src.independent import quality_mask

    weights = {}
    for i in np.where(d.year >= 2023)[0]:
        with np.load(cache / (str(d[i].date()) + ".npz")) as z:
            ok = quality_mask(
                z["SST"][1],
                z["time"][1],
                [z[k + "_mask"][1] for k in ["land", "coast", "sea_ice", "noobs"]],
                q["a"],
            )[q["a"]]
            if ok.sum() >= 20:
                weights[i] = q["w"] * ok / q["w"][ok].sum()
    calculate("external_decay_intervals", pd.read_pickle(cache / "expanded.pkl"))
else:
    preds = generate()
    pd.to_pickle(preds, cache / "expanded.pkl")
    for key in ["descriptive_intervals", "decay_reference_intervals"]:
        calculate(key, preds)
