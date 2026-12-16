from core import *
from shapely.geometry import box
from src.evaluation.research_experiment import run_research_fold
from src.independent import paired_loss_interval

conf = read(H / "configs/research.json")
geom = shape(read(cache / "1947")["features"][0]["geometry"])
fields = []
for i in range(192):
    with xr.open_dataset(cache / str(i)) as ds:
        fields.append(ds.sst.sel(lat=slice(31, 42), lon=slice(117, 128)).load())
x = xr.concat(fields, "time")
mets = []
yrs = []
rows = []
for name, g in zip(conf["domains"], [geom, box(117, 31, 127, 39), geom.buffer(-0.125)]):
    mask = grid_mask(g, x.lat, x.lon) & x[0].notnull()
    weights = np.cos(np.deg2rad(x.lat)).broadcast_like(mask).where(mask, 0)
    s = x.where(mask).weighted(weights).mean(("lat", "lon")).to_series()
    for fold in conf["folds"]:
        a = run_research_fold(s, fold, conf)
        ctx = dict(domain=name, fold=fold["name"])
        mets.append(a["metrics"].assign(**ctx))
        yrs.append(a["yearly"].assign(**ctx))
        test = a["predictions"].query("split=='test'").copy()
        test["loss"] = (test.predicted_sst_celsius - test.observed_sst_celsius) ** 2
        for h, q in test.groupby("horizon_days"):
            b = q.pivot(index="date", columns="model", values="loss")
            for k in b:
                for n in (
                    sorted({max(h, j) for j in [15, 30, 60]})
                    if k.startswith(("ar_", "ridge_"))
                    else [30]
                ):
                    rows.append(
                        dict(
                            **ctx,
                            horizon_days=h,
                            model=k,
                            **paired_loss_interval(b[k], b.persistence, n, conf)
                        )
                    )
for frame, filename, keys in [
    (pd.concat(mets), "metrics", []),
    (pd.concat(yrs), "yearly_metrics", ["year"]),
    (pd.DataFrame(rows), "block_sensitivity", ["bootstrap_block_days"]),
]:
    old = pd.read_csv(P / "results" / (filename + ".csv"))
    result = old.merge(
        frame,
        on=["domain", "fold", "model", "horizon_days"] + keys,
        suffixes=["", "_new"],
        validate="one_to_one",
    )
    assert len(result) == len(old) == len(frame)
    result.to_csv(L / ("fold_" + filename + ".csv"), index=False)
    print(
        filename,
        len(result),
        {
            k: abs(result[k] - result[k + "_new"]).max()
            for k in old
            if k + "_new" in result
        },
    )
