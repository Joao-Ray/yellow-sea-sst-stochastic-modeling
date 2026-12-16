"""Exploratory conditional-on-support diagnostics. Run from repo with PYTHONPATH=."""

from pathlib import Path
import numpy as np, pandas as pd
from src.statistics.partial_identification import lens, tie_radius
from src.statistics.ranking_stability import sensitivity, crossing
from src.statistics.bootstrap_inference import draws, means, hac
from src.statistics.multi_model_ranking import flips, ranks, concordance
from src.statistics.hypothesis_tests import bands, rank_set
from src.statistics.ranking_reversal import reversal

L = Path(__file__).resolve().parents[1] / "logs"
df = pd.read_csv(L / "daily.csv", parse_dates=["date"]).set_index("date")
models = ["AP", "AR1", "EOF", "VAR", "Ridge", "Tree", "Clim"]
N = 1999
seed = 260216
outputs = {
    k: []
    for k in [
        "pairs",
        "uncertainty",
        "rank",
        "matrix",
        "concordance",
        "intervals",
        "lens",
        "joint",
    ]
}
for h in [1, 7, 30]:
    for era in ["2023-25", "2026"]:
        z = df[(df.h == h) & ((df.index.year == 2026) == (era == "2026"))]
        label = dict(era=era, h=h)
        assert z.index.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all()
        for a, b in [("Tree", "EOF"), ("Selected", "RegionalAP"), ("Tree", "AP")]:
            name = a + b
            lab = dict(**label, pair=name)
            D = lambda k: z[k + "_" + b] - z[k + "_" + a]
            pair = pd.DataFrame(
                dict(
                    O=D("O"),
                    A=D("A"),
                    F=D("F"),
                    g2=z["g2_" + name],
                    r2=z.r2,
                    bias=z.bias,
                    g=z["g_" + name],
                    ab=z["abs_" + name],
                )
            )
            pair["flip"] = (
                (np.sign(pair.O) * np.sign(pair.A) < 0)
                .astype(float)
                .where(pair.O.notna())
            )
            pair["tie"] = (
                ((pair.O == 0) | (pair.A == 0)).astype(float).where(pair.O.notna())
            )
            for group, mask in [
                ("all", z.cover > 0),
                ("JJA", z.index.month.isin([6, 7, 8])),
                ("DJF", z.index.month.isin([12, 1, 2])),
                ("low", z.cover < 0.35),
                ("high", z.cover >= 0.35),
            ]:
                x = pair[mask].dropna()
                m = x.mean()
                G, R = np.sqrt(m.g2), np.sqrt(m.r2)
                cap = 2 * G * R
                shift = m.A - m.O
                assert np.isclose(shift, z.loc[x.index, "shift_" + name].mean())
                outputs["pairs"].append(
                    dict(
                        **lab,
                        group=group,
                        n=len(x),
                        O=m.O,
                        A=m.A,
                        full_same_days=m.F,
                        all_O_calendar=D("F").mean() if group == "all" else np.nan,
                        shift=shift,
                        cap=cap,
                        cosine=shift / cap,
                        G=G,
                        R=R,
                        mean_term=2 * m.g * m.bias,
                        centered=shift - 2 * m.g * m.bias,
                        threshold=abs(m.O) / (2 * G),
                        OSI=sensitivity(m.O, shift),
                        tie_fraction=crossing(m.O, m.A),
                        flip_days=int(x.flip.sum()),
                        daily=m.flip,
                        tie_days=int(x.tie.sum()),
                        r_min=R / 2,
                        r_tie=tie_radius(m.O, m.A, G, R),
                        weight=z.loc[x.index, "cover"].mean(),
                    )
                )
                if group == "all":
                    for frac in [0.5, 0.501, 0.51, 0.55, 0.6, 0.75, 1.0]:
                        r = frac * R
                        lo, hi = lens(m.O, m.A, G, R, r, r)
                        outputs["lens"].append(
                            dict(
                                **lab,
                                ratio=frac,
                                r=r,
                                lo=lo,
                                hi=hi,
                                box_lo=max(m.O, m.A) - 2 * r * G,
                                box_hi=min(m.O, m.A) + 2 * r * G,
                            )
                        )
            pair["shift"] = pair.A - pair.O
            for block in [30, 60]:
                for method in ["moving", "circular", "stationary"]:
                    idx = draws(len(z), block, N, seed, method)
                    y = pair[["O", "A", "shift", "flip"]]
                    mu = y.mean().values
                    rep = means(y, idx)
                    for k, col in enumerate(y):
                        lo, hi = np.quantile(rep[:, k], [0.025, 0.975])
                        outputs["intervals"].append(
                            dict(
                                **lab,
                                method=method,
                                block=block,
                                metric=col,
                                mean=mu[k],
                                lo=lo,
                                hi=hi,
                                hac=hac(y[col], block - 1),
                            )
                        )
                    event = rep[:, 0] * rep[:, 1] < 0
                    freq = event.mean()
                    outputs["uncertainty"].append(
                        dict(
                            **lab,
                            method=method,
                            block=block,
                            opposite=freq,
                            mcse=np.sqrt(freq * (1 - freq) / N),
                            change_O=(rep[:, 0] * mu[0] < 0).mean(),
                            change_A=(rep[:, 1] * mu[1] < 0).mean(),
                            normal_plugin=reversal(mu[:2], np.cov(rep[:, :2].T)),
                        )
                    )
        X = z[[k + "_" + m for k in ["O", "A"] for m in models]]
        assert (X.isna().sum(axis=1).isin([0, 14])).all()
        p = X.mean().values.reshape(2, 7)
        tau, rho = concordance(*p)
        outputs["concordance"].append(dict(**label, tau=tau, rho=rho))
        for block in [30, 60]:
            lab = dict(**label, block=block)
            reps = means(X, draws(len(z), block, N, seed)).reshape(N, 2, 7)
            fm = flips(*reps.transpose(1, 0, 2))
            i, j = np.triu_indices(7, 1)
            point = (p[:, j] - p[:, i]).ravel()
            sims = (reps[:, :, j] - reps[:, :, i]).reshape(N, -1)
            low, high, q = bands(point, sims)
            for u, v in zip(i, j):
                outputs["matrix"].append(
                    dict(
                        **lab,
                        a=models[u],
                        b=models[v],
                        D_O=p[0, v] - p[0, u],
                        D_A=p[1, v] - p[1, u],
                        frequency=fm[u, v],
                    )
                )
            for k, prod in enumerate(["O", "A"]):
                P, mean, entropy = ranks(reps[:, k])
                lo, hi = np.zeros((2, 7, 7))
                lo[i, j], hi[i, j] = low.reshape(2, -1)[k], high.reshape(2, -1)[k]
                lo[j, i], hi[j, i] = -hi[i, j], -lo[i, j]
                rl, ru = rank_set(lo, hi)
                for u, v in zip(i, j):
                    outputs["joint"].append(
                        dict(
                            **lab,
                            product=prod,
                            a=models[u],
                            b=models[v],
                            lo=lo[u, v],
                            hi=hi[u, v],
                            critical=q,
                        )
                    )
                for u, m in enumerate(models):
                    outputs["rank"].append(
                        dict(
                            **lab,
                            product=prod,
                            model=m,
                            mse=p[k, u],
                            expected=mean[u],
                            best=P[u, 0],
                            top3=P[u, :3].sum(),
                            entropy=entropy[u],
                            lower=rl[u],
                            upper=ru[u],
                            **{f"r{r+1}": x for r, x in enumerate(P[u])},
                        )
                    )
for key, rows in outputs.items():
    pd.DataFrame(rows).to_csv(L / (key + ".csv"), index=False)
    print(key, len(rows))
print("seed", seed, "draws", N)
