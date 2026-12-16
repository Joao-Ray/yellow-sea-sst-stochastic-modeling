"""Eight internal evidence checks. No network or platform-level raw data needed."""

import pandas as pd
import numpy as np
from pathlib import Path
import hashlib, subprocess

D = Path(__file__).resolve().parents[1]
L = D / "logs"


def load(name):
    return pd.read_csv((D if name.isupper() else L) / (name + ".csv"))


def note(i, *a):
    print(i, "checked", *a, flush=True)


assert (
    "regional AR and anomaly persistence in 2026"
    in next((D.parents[1] / "paper").glob("*.txt")).read_text()
)
assert not load("inherit").pdf_match.any()
note(1, len(load("inherit")), "baseline files and correction")
x = load("DATA_MANIFEST")
assert len(x[x.phase == 3]) == len((L / "downloads.jsonl").read_text().splitlines())
a = load("anchor").query("group=='joint3h' and source=='Argo5'")
assert a.records.sum() == 0
note(2, len(x), "attempts and inherited entries, zero strict Argo records")
b = load("PARTIAL_IDENTIFICATION_RESULTS")
assert (b.query("ratio>=.5").outer == "unresolved").all()
v = b.query(
    "era=='dev' and pair=='TreeEOF' and group=='all' and h==30 and ratio==.55"
).iloc[0]
assert np.isclose(
    1 - v.lens_width / v.intersection_width, 0.1 + load("hypotheses").iloc[1].D
)
note(3, b.outer.value_counts().to_dict())
p = pd.read_csv(D.parent / "phase_01_audit/logs/direct_inference.csv")
np.testing.assert_allclose(p.p_bootstrap_two_sided, [0.001, 0.002, 0.9005, 0.9115])
a = load("DIRECT_MODEL_COMPARISON").query("era=='dev' and prod=='A' and subset=='all'")
assert a.D.nunique() == 1 and (a.lo < 0).all() and (a.hi > 0).all()
note(4, "historical p intact", a.D.mean())
z = load("DELAY_SENSITIVITY_RESULTS")
assert z.groupby(["era", "product"]).n.nunique().max() == 1
assert (load("training").train_end == "2019-12-31").all()
note(5, len(z), "delayed results", (L / "replay.txt").read_text().splitlines())
assert (
    load("MONTHLY_RANKING_RESULTS")
    .groupby(["product", "month", "h"])["rank"]
    .sum()
    .eq(36)
    .all()
)
assert load("zones").query("zone=='cold' and era=='dev'").scored.iloc[0] > 0
note(6, "monthly rankings and summer subsurface screen")
assert load("kernels").converged.all()
assert load("calibration").coverage.between(0, 1).all()
note(7, len(load("kernels")), "fits, intervals", len(load("calibration")))
for f in sorted((D / "figures").glob("*.pdf")):
    assert "Pages:" in subprocess.check_output(["pdfinfo", str(f)], text=True)
assert (
    len(list((D / "figures").glob("*.pdf")))
    == len(pd.read_csv(D / "figures/captions.csv"))
    == 19
)
assert "60 passed" in (L / "tests.txt").read_text()
note(8, "PDF checks, captions, tests")
