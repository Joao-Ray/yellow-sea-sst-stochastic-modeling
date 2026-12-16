from core import *
from src.independent import quality_mask
from src.evaluation.calibration import empirical_radius

q = np.load(cache / "cube.npz")
s = pd.Series(q["s"], index=pd.DatetimeIndex(q["d"]))
print("7d 2026 JJA interval score contrast with 2022 calibration")
for k, pred in dict(frozen_means(s, f, 7), raw_persistence=s.shift(7)).items():
    radius = empirical_radius(s.loc["2022"], pred.loc["2022"])["radius_celsius"]
    e = abs(s - pred).loc["2026-06":"2026-08"]
    print(
        k,
        radius,
        (e <= radius).mean(),
        (2 * radius + 40 * np.maximum(e - radius, 0)).mean(),
    )
z = pd.read_pickle(cache / "daily2026.pkl")
for ps in ["ascending", "descending"]:
    x = z[(z.domain == "source") & (z.h == 30) & (z.passage == ps)]
    y = x.pivot(
        index="date", columns="model", values=["analysis", "mse", "interaction"]
    )
    a = y.xs("frozen_anomaly_projection", level=1, axis=1) - y.xs(
        "frozen_selected_projection", level=1, axis=1
    )
    print(
        ps,
        a.mean().to_dict(),
        "identity residual",
        abs(a.mse - a.analysis - a.interaction).max(),
    )
