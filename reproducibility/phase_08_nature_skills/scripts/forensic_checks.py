"""Check archived scientific values and derive an unsigned JSON view of the signed record."""

import hashlib
import json
from pathlib import Path
import subprocess

import pandas as pd
from scipy.stats import spearmanr

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parents[1]
BASE = PHASE.parent / "phase_07_robust_identifiability"
PRIOR = "0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6"


def audit():
    layouts = pd.read_csv(BASE / "results/network_layouts.csv")
    six = layouts.query("cost == 6 and method in ['directional', 'robust']")
    locations = {k: list(zip(d.site, d.depth)) for k, d in six.groupby("method")}
    assert locations["directional"] == locations["robust"]
    print("Six-unit shared layout", locations["directional"])
    ops = pd.read_csv(BASE / "results/network_operating.csv")
    print(ops.query("cost==6 and law=='correlated_shift' and method in ['directional','robust']")
          [["method", "coverage", "correct", "width"]].to_string(index=False))
    section = pd.read_csv(BASE / "source_data/physical_monthly_diagnostics.csv", parse_dates=["month"])
    print("Month counts", section.month.dt.month.value_counts().sort_index().to_dict())
    for dropped, _ in section.groupby(section.month.dt.year):
        keep = section.loc[section.month.dt.year.ne(dropped)].copy()
        pair = ["residual_proxy", "mean_shift"]
        surviving = keep.groupby(keep.month.dt.month)[pair]
        sums, count = surviving.transform("sum"), surviving.transform("size")
        anomalies = (keep[pair] - sums.sub(keep[pair]).div(count - 1, axis=0)).dropna()
        rho = spearmanr(anomalies.iloc[:, 0], anomalies.iloc[:, 1]).statistic
        print(f"Recomputed climatology after deleting {dropped}: rho={rho:+.4f}, n={len(anomalies)}")
    bundle = BASE / "source_data/rehearsal"
    signed = bundle / "STAGE_MANIFEST.json"
    raw = signed.read_bytes()
    variant = raw.removesuffix(b"\\n") + b"\n"
    assert raw.endswith(b"\\n")
    json.loads(variant)
    unsigned = PHASE / "review/STAGE_MANIFEST_UNSIGNED_VIEW.json"
    unsigned.write_bytes(variant)
    cmd = ["openssl", "ts", "-verify", "-in", str(bundle / "manifest.tsr"),
           "-CAfile", str(bundle / "freetsa_root.pem"), "-untrusted", str(bundle / "freetsa_leaf.pem")]
    right = subprocess.run([*cmd, "-data", str(signed)], capture_output=True, text=True)
    wrong = subprocess.run([*cmd, "-data", str(unsigned)], capture_output=True, text=True)
    assert right.returncode == 0 and wrong.returncode != 0, (right.stderr, wrong.stderr)
    print("Original manifest SHA-256", hashlib.sha256(raw).hexdigest(), "TSA", right.stdout.strip())
    print("Unsigned parsed view SHA-256", hashlib.sha256(variant).hexdigest(), "TSA rejects changed bytes")
    inherited = subprocess.check_output(["git", "diff", "--name-only", PRIOR, "--", str(BASE),
                                         str(PHASE.parent / "phase_06a_figure_upgrade")], cwd=ROOT, text=True)
    assert not inherited, inherited
    print("Phase 6A and Phase 7 files are byte-preserved relative to the pinned Git parent")


if __name__ == "__main__":
    audit()
