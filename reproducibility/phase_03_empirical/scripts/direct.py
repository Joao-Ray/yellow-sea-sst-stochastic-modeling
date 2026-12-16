from base import *
from src.statistics.bootstrap_inference import draws, hac, means
from scipy.stats import norm, t
from statsmodels.stats.multitest import multipletests

dd = pd.read_csv(B / "logs/daily.csv").query("h==30").set_index("date")
assert np.array_equal(pd.to_datetime(dd.index), dates)
df = (
    pd.read_csv(L / "delay_daily.csv.gz")
    .query("h==30 and product=='A'")
    .pivot(index="date", columns=["delay", "model"], values="mse")
    .reindex(dd.index)
)
n = dev.sum()


def arr(k):
    return dd[k].to_numpy()


loss = arr("A_EOF") - arr("A_Tree")
change = (df[16, "EOF"] - df[16, "Tree"]).values - loss
np.testing.assert_allclose(loss, (df[0, "EOF"] - df[0, "Tree"]).values, atol=2e-6)
res = []


def summary(x, r):
    a, b = np.nanquantile(r, [0.025, 0.975])
    return dict(
        D=x,
        lo=a,
        hi=b,
        p=(1 + np.sum(abs(r - np.nanmean(r)) >= abs(x))) / (1 + np.isfinite(r).sum()),
        reps=np.isfinite(r).sum(),
    )


for era, ind in [("dev", dev), ("2026", ~dev)]:
    for prod in ["A", "O", "F"]:
        u, v = arr(prod + "_EOF")[ind], arr(prod + "_Tree")[ind]
        groups = {
            "all": np.ones(len(u), bool),
            **{s: seas[ind] == s for s in np.unique(seas[ind])},
        }
        if era == "dev":
            groups.update(
                {f"exclude{y}": dates.year[ind] != y for y in range(2023, 2026)}
            )
        for name, idx in groups.items():
            x = np.where(idx, u - v, np.nan)
            N = np.isfinite(x).sum()
            m = np.nanmean(x)
            rE, rT = [np.sqrt(np.nanmean(np.where(idx, y, np.nan))) for y in [u, v]]
            for b in ([30, 60] if name == "all" else [60]):
                se = hac(x, b - 1)
                for method in (
                    ["circular", "moving", "stationary"]
                    if name == "all"
                    else ["circular"]
                ):
                    I = draws(len(x), b, 1999, 3103, method)

                    def boot(a):
                        z = np.where(idx, a, np.nan)[I]
                        return (
                            np.nansum(z, 1)
                            / np.maximum(1, np.isfinite(z).sum(1))
                            * np.where(np.isfinite(z).any(1), 1, np.nan)
                        )

                    gain = 100 * (1 - np.sqrt(boot(v) / boot(u)))
                    g0, g1 = np.nanquantile(gain, [0.025, 0.975])
                    res.append(
                        dict(
                            era=era,
                            prod=prod,
                            subset=name,
                            method=method,
                            block=b,
                            n=N,
                            rmse_E=rE,
                            rmse_T=rT,
                            gain=100 * (1 - rT / rE),
                            gain_lo=g0,
                            gain_hi=g1,
                            **summary(m, boot(x)),
                            se=se,
                            DM=m / se,
                            DM_p=2 * norm.sf(abs(m / se)),
                            HLN_p=(
                                2
                                * t.sf(
                                    abs(m / se) * np.sqrt((N + 1 - 60 + 870 / N) / N),
                                    N - 1,
                                )
                                if N == len(u)
                                else np.nan
                            ),
                            TOST_p=norm.sf((0.1 - abs(m)) / se),
                        )
                    )
save(res, "DIRECT_MODEL_COMPARISON")
I = draws(n, 60, 1999, 3103)
J = draws(sum(~dev), 60, 1999, 3103)


def est(x, i=I):
    return np.nanmean(x), np.nanmean(x[i], 1)


def contrast(a, b):
    return tuple(x - y for x, y in zip(a, b))


r = []
q = np.load(C / "cube.npz")
for path in sorted(P.glob("cal*.npz")):
    dt = pd.Timestamp(path.stem[3:])
    a = np.load(path)["y"]
    m = np.isfinite(a)
    if sum(m) < 20:
        continue
    r.append(
        dict(
            date=dt,
            season=["DJF", "MAM", "JJA", "SON"][dt.month % 12 // 3],
            bias=np.average(
                q["v"][pd.DatetimeIndex(q["d"]).get_loc(dt), m] - a[m], weights=w[m]
            ),
            cells=sum(m),
        )
    )
save(r, "earlier")
g = arr("g_SelectedRegionalAP")[~dev]
bias = arr("bias")[~dev]
shift = arr("shift_SelectedRegionalAP")[~dev]
print(
    "max daily departure from spatial constant approximation",
    np.nanmax(abs(shift - 2 * g * bias)),
)
np.testing.assert_allclose(shift, 2 * g * bias, atol=2e-6)
d0 = (arr("O_RegionalAP") - arr("O_Selected"))[~dev]
h = []
rev = []
for label, fit in [
    ("2017-19", pd.DataFrame(r)),
    ("2023-25", pd.DataFrame(dict(season=seas[dev], bias=arr("bias")[dev]))),
]:
    b = fit.groupby("season").bias.mean()
    adjust = 2 * g * b.loc[seas[~dev]].values
    if label == "2023-25":
        h.append(est(adjust, J))
    for name, idx in [
        ("all", ok[~dev]),
        ("low", cover[~dev] < 0.35),
        ("high", cover[~dev] >= 0.35),
    ]:

        def avg(y):
            return np.nanmean(y[idx])

        row = dict(
            fit=label,
            group=name,
            n=np.isfinite(g[idx]).sum(),
            mean=2 * avg(g) * avg(bias),
            centered=avg(shift) - 2 * avg(g) * avg(bias),
        )
        for key, y in [
            ("O", d0),
            ("A", d0 + shift),
            ("shift", shift),
            ("corrected", shift - adjust),
        ]:
            m, z = est(np.where(idx, y, np.nan), J)
            row[key] = m
            row[key + "_lo"], row[key + "_hi"] = np.nanquantile(z, [0.025, 0.975])
        rev.append(row)
save(rev, "reversal")
x = np.stack(
    [arr("O_EOF") - arr("O_Tree"), loss, arr("g2_TreeEOF"), arr("r2")], axis=1
)[:n]


def reduction(x):
    a, b, G2, R2 = x.T
    u = abs(a - b) / (2 * np.sqrt(G2 * R2))
    k = 0.55
    return (
        1
        - np.where(
            u >= 1 / (2 * k), 1, 2 * np.sqrt((k * k - 0.25) * (1 - u * u)) / (2 * k - u)
        )
        - 0.10
    )


h.append((reduction(np.nanmean(x, 0)), reduction(means(x, I))))
h.append(
    contrast(
        *[est(np.where(seas[dev] == s, loss[dev], np.nan)) for s in ["DJF", "JJA"]]
    )
)
h.extend([est(loss[dev]), est(change[dev])])
test = pd.DataFrame(
    [summary(*v) for v in h], index=["H" + str(i + 1) for i in range(5)]
)
test["holm"] = multipletests(test.p, method="holm")[1]
print(test)
save(test.rename_axis("test").reset_index(), "hypotheses")
# Long-run Gaussian design and conditional resampling under an additive 0.1 alternative.
power = []
for b in [30, 60, 90, 120]:
    x = loss[:n]
    sd = hac(x, b - 1) * np.sqrt(n)
    need = int(np.ceil(((norm.ppf(0.975) + norm.ppf(0.8)) * sd / 0.1) ** 2))
    for m in [365, 1095, 3652, need]:
        rng = np.random.default_rng(421 + b)
        yy = np.tile(np.nan_to_num(x - np.nanmean(x)), 2)

        def blocks(y):
            return np.convolve(y, np.ones(b), "valid")[:n]

        den = blocks(np.isfinite(np.tile(x, 2)))
        val = blocks(yy)
        runs = []
        for _ in range(20):
            j = rng.integers(n, size=(100, int(np.ceil(m / b))))
            runs.extend(val[j].sum(1) / den[j].sum(1))
        noise = np.array(runs)
        power.append(
            dict(
                block=b,
                days=m,
                sd=sd,
                need=need,
                sim_days=j.shape[1] * b,
                rate=np.mean(abs(noise + 0.1) > np.quantile(abs(noise), 0.95)),
            )
        )
save(power, "power")
