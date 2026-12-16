from core import *
from src.data.download_processes import validate_forcing
from src.models.process_transfer import feature_matrix, fit_increment
from src.evaluation.publication_stats import holm_adjust

info = read(P / "process_transfer/results/provenance.json")
q = np.load(cache / "cube.npz")
d = pd.DatetimeIndex(q["d"])
names = ["yellow_bohai", "northern_ecs"]
frames = {k: {} for k in names}
check = []
for i, r in enumerate(info["forcing_files"], 1818):
    p = cache / str(i)
    var = r["variable"]
    with xr.open_dataset(p) as ds:
        a = validate_forcing(ds, var, r["date_start"], r["date_end"])[var]
        check.append(
            dict(
                variable=var,
                start=r["date_start"],
                days=len(a.time),
                unit=a.units,
                min=float(a.min()),
                max=float(a.max()),
                same_response=hashlib.sha256(p.read_bytes()).hexdigest()
                == r["response_sha256"],
            )
        )
        for k, m in info["forcing_mapping"].items():
            sub = a.sel(
                lat=xr.DataArray(m["lat"], dims="cell"),
                lon=xr.DataArray(m["lon"], dims="cell"),
            )
            assert abs(sum(m["weight"]) - 1) < 1e-10
            frames[k].setdefault(var, []).append(
                pd.Series(
                    sub.values.astype(float) @ m["weight"], index=a.time.to_index()
                )
            )
pd.DataFrame(check).to_csv(L / "forcing_files.csv", index=False)
weather = []
for k in names:
    z = pd.DataFrame({i: pd.concat(j).sort_index() for i, j in frames[k].items()})
    assert (
        z.index.equals(pd.date_range("2010-01-01", "2025-12-31"))
        and not z.isna().any().any()
    )
    z.to_csv(cache / (k + "_forcing.csv"), index_label="date")
    weather.append(z)
ss = [pd.Series(q[k], index=d).loc[:"2025"] for k in ["s", "b"]]
params = read(P / "process_transfer/results/parameters.json")
rows = []
for h in [1, 7, 30]:
    for fam in ["ridge", "trees"]:
        base = {}
        for group in ["sst", "sst_heat", "sst_heat_wind"]:
            hp = params[f"{fam}__{group}__h{h}"]["source"]["hyperparameter"]
            x = [feature_matrix(s, w, h, group) for s, w in zip(ss, weather)]
            models = [
                fit_increment(*xx, s, fam, hp, "2019-12-31") for xx, s in zip(x, ss)
            ]
            for i, j, fit in [
                (0, 0, "source_local"),
                (1, 0, "source_transfer"),
                (1, 1, "destination_local"),
            ]:
                loss = (models[j].predict(*x[i]) - ss[i]).loc["2023":"2025"] ** 2
                if group == "sst":
                    base[fit] = loss
                    continue
                for block in [30, 60]:
                    rows.append(
                        dict(
                            domain=names[i],
                            fitting=fit,
                            family=fam,
                            group=group,
                            horizon_days=h,
                            rmse_skill=1 - np.sqrt(loss.mean() / base[fit].mean()),
                            **paired_block_inference(
                                loss, base[fit], block, 1999, 20261016
                            ),
                        )
                    )
t = pd.DataFrame(rows)
t["holm"] = t.groupby("bootstrap_block_days").p_bootstrap_two_sided.transform(
    lambda x: holm_adjust(x.to_numpy())
)
t.to_csv(L / "forcing.csv", index=False)
