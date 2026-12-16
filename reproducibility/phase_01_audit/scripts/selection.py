from core import *
from src.models.spatial_benchmarks import select_benchmarks

q = np.load(cache / "cube.npz")
d = pd.DatetimeIndex(q["d"])
sp = load_spatial(P / "submission/results/spatial_parameters.json")
var, trees, sel = select_benchmarks(
    q["v"].astype(float), d, sp, read(H / "configs/confirmation.json")
)
sel.to_csv(L / "selection.csv", index=False)
print(var.order, var.alpha, var.spectral_radius)
a = np.load(cache / "grid.npz")
cycle, anomaly, scores = project_modes(q["v"], d, sp)
for h, t in trees.items():
    p = reconstruct(cycle, anomaly, scores, t.predict(scores, d), sp, h)[
        d.year >= 2023
    ].astype("f4")
    print(
        h,
        t.n_training,
        t.estimator.min_samples_leaf,
        t.estimator.max_features,
        np.max(abs(p - a[f"{h}_eof_extra_trees"])),
    )
