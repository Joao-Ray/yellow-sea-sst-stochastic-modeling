from core import *
from src.models.process_transfer import fit_increment
from src.models.anomaly_transfer import design, ClimateScale, decode, fit_seasonal
from src.anomaly_benchmarks import fit_decay

q = np.load(cache / "cube.npz")
d = pd.DatetimeIndex(q["d"])
ss = [pd.Series(q[k], index=d) for k in ["s", "b"]]
end = "2019-12-31"
cs = []
phi = []
for s in ss:
    cycle = fit_seasonal(s.loc[:end], harmonics=3, trend=True)
    c = ClimateScale(cycle, (s - cycle.predict(d)).loc[:end].std(ddof=0), {}, {}, end)
    cs.append(c)
    phi.append(fit_decay(c.state(s), end)[0])
print("decays", phi)
rows = []


def score(name, h, y, p):
    for period, mask in [
        ("2023-2025", (d.year >= 2023) & (d.year <= 2025)),
        ("2026-Jan-Aug", d.year == 2026),
    ]:
        e = (p - y)[mask]
        assert np.isfinite(e).all()
        rows.append(
            dict(
                period=period,
                name=name,
                h=h,
                n=len(e),
                rmse=np.sqrt((e**2).mean()),
                bias=e.mean(),
                mae=e.abs().mean(),
            )
        )


for h in [1, 7, 30]:
    c = cs[1]
    b = ss[1]
    for name, r in zip(
        ["source_ar1", "local_ar1", "persistence", "climate"], phi + [1, 0]
    ):
        score(name, h, b, c.decode(c.state(b).shift(h) * r**h))
    for ex, rep in [
        ("process", "raw"),
        ("anomaly", "raw"),
        ("anomaly", "seasonal_anomaly"),
    ]:
        params = read(P / (ex + "_transfer/results/parameters.json"))
        for fam in ["ridge", "trees"]:
            key = f"{fam}__sst__h{h}"
            hp = (
                params[key]["source"]
                if ex == "process"
                else params[rep + "__" + key + "__yellow_bohai"]
            )["hyperparameter"]
            inputs = [design(s, None, c, rep, h, "sst") for s, c in zip(ss, cs)]
            for train in ([0, 1] if ex == "process" else [0]):
                fit = fit_increment(*inputs[train], fam, hp, end)
                for i in range(train, 2):
                    pred = decode(fit.predict(*inputs[i][:2]), cs[i], rep)
                    score(
                        "_".join(
                            [ex, rep, fam, ["source", "transfer", "local"][train + i]]
                        ),
                        h,
                        ss[i],
                        pred,
                    )
pd.DataFrame(rows).to_csv(L / "transfer.csv", index=False)
s = ss[0]
c = cs[0]
rows = []
for h in (1, 7, 30):
    for delay in (0, 1, 7, 14, 16):
        k = h + delay
        x, o, y = design(s, None, c, "raw", k, "sst")
        x.loc[:"2010-03-17"] = np.nan
        fit = fit_increment(x, o, y, "ridge", 10, end)
        assert fit.training_rows == 3576
        pred = fit.predict(x, o)
        for period, mask in [
            ("2023-2025", (d.year >= 2023) & (d.year <= 2025)),
            ("2026-Jan-Aug", d.year == 2026),
        ]:
            loss = ((pred - s) ** 2)[mask]
            for name, r in [("ap", 1), ("ar1", phi[0]), ("raw", None)]:
                ref = o if r is None else c.decode(c.state(s).shift(k) * r**k)
                base = ((ref - s) ** 2)[mask]
                row = dict(
                    period=period,
                    h=h,
                    delay=delay,
                    reference=name,
                    rmse=loss.mean() ** 0.5,
                    base=base.mean() ** 0.5,
                    skill=100 * (1 - (loss.mean() / base.mean()) ** 0.5),
                )
                for block in [30, 60]:
                    z = paired_block_inference(loss, base, block, 1999, 20261016)
                    row["lower" + str(block)] = 100 * z["skill_ci_lower"]
                    row["upper" + str(block)] = 100 * z["skill_ci_upper"]
                rows.append(row)
pd.DataFrame(rows).to_csv(L / "age.csv", index=False)
