"""Check anchor extrapolation, geometry and data provenance."""

import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from src.statistics.partial_identification import lens

P4 = Path("../phase_04_validation")
out = Path("results")
m = pd.read_csv(P4 / "logs/matching.csv")
cols = ["km", "h"]
held = m.query("split=='hold'").set_index(cols)
cal = m.query("split=='cal'").set_index(cols)
s = cal.upperO + cal.upperA
q = pd.DataFrame(
    {
        "budget_sum": s,
        "held_span": held.R,
        "min_common_scale": held.R / s,
        "min_density_bound_if_only_scaling": (held.R / s) ** 2,
        "held_days": held.days,
        "held_platforms": held.platforms,
    }
)
q.to_csv(out / "anchor_transport.csv")
# Four-cell contrast with exactly measured sums on two observed coordinates.
# Preserve the product of the observed feasible set and the missing box.
g = np.array([0.7, -0.5, 0.4, -0.2])
cases = []
for unobserved in ([2, 3], [0, 1], []):
    h = np.eye(4)[[i for i in range(4) if i not in unobserved]]
    expected = np.abs(g[unobserved]).sum()
    kw = dict(
        A_eq=h if len(h) else None,
        b_eq=np.full(len(h), 0.5) if len(h) else None,
        bounds=(0, 1),
        method="highs",
    )
    width = -linprog(-g, **kw).fun - linprog(g, **kw).fun
    assert np.isclose(width, expected)
    cases.append([str(unobserved), expected, width])
pd.DataFrame(cases, columns=["unobserved", "formula_width", "LP_width"]).to_csv(
    out / "geometry_checks.csv", index=False
)
logs = [*P4.glob("logs/*.jsonl"), Path("logs/acquisition.jsonl")]
manifest = []
for f in logs:
    for raw in f.read_text().splitlines():
        row = json.loads(raw)
        manifest.append(
            [
                str(f),
                row.get("key", row.get("name")),
                row.get("url"),
                row.get("sha256"),
                row.get("status"),
                row.get("n", row.get("bytes")),
                row.get("failure", row.get("error")),
            ]
        )
pd.DataFrame(
    manifest, columns="log key endpoint sha256 http bytes failure".split()
).to_csv("DATA_MANIFEST.csv", index=False)
checks = {
    "phase4_base_tree": "0b18f50463464949e67c5d9ce6d1bad3daed62bb",
    "plots": [p.name for p in sorted(Path("figures").glob("*.pdf"))],
    "inputs": {
        f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
        for f in [
            str(P4 / "PROSPECTIVE_PROTOCOL.json")
            if (P4 / "PROSPECTIVE_PROTOCOL.json").exists()
            else "../phase_03_empirical/PROSPECTIVE_PROTOCOL.json",
            "PROTOCOL.md",
        ]
    },
}
assert len(checks["plots"]) == 9
Path("logs/checks.json").write_text(json.dumps(checks, indent=2))
