from pathlib import Path
import pandas as pd, numpy as np

D = Path(__file__).resolve().parents[1]
L = D / "logs"
df = pd.read_csv(D / "PARTIAL_IDENTIFICATION_RESULTS.csv")
r = []
for col in ["point_O", "point_A", "CS", "intersection", "lens", "outer"]:
    for k, z in df.groupby("ratio"):
        r.append(
            dict(
                method=col,
                ratio=k,
                n=len(z),
                declared=z[col].isin(["first", "second"]).mean(),
                incompatible=z[col].eq("incompatible").mean(),
                unresolved=z[col].eq("unresolved").mean(),
                width=z[col + "_width"].mean() if col + "_width" in z else np.nan,
            )
        )
pd.DataFrame(r).to_csv(L / "decisions.csv", index=False)
pd.read_csv(L / "kernels.csv").groupby(["mode", "field", "season", "model"])[
    ["km", "rho", "nugget", "sill", "shape", "km2", "rho2"]
].agg(["min", "max", "std"]).to_csv(L / "parameter_spread.csv")
d = pd.read_csv(L / "availability.csv")
assert not d.duplicated(["day", "pre"]).any()
print(d.groupby("pre").lag.agg(["min", "median", "max"]))
print(
    df.apply(lambda col: col.isin(["first", "second"]).sum()).loc[
        ["point_O", "point_A", "CS", "intersection", "lens", "outer"]
    ]
)
print("minimum draws", df.draws.min())
