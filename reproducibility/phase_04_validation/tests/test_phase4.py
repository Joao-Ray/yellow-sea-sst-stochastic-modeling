from pathlib import Path
import pandas as pd, numpy as np, hashlib, json, sys, itertools
from PIL import Image
from src.statistics.partial_identification import lens

sys.path.insert(0, "scripts")
import sim


def test_freeze():
    for row in Path("configs/freeze.sha256").read_text().splitlines():
        digest, f = row.split()
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest() == digest
    assert (
        hashlib.sha256(
            Path("../phase_03_empirical/PROSPECTIVE_PROTOCOL.json").read_bytes()
        ).hexdigest()
        == "73fe1dc6ea1f8d91f6e5dfc76088d9e74d204147868c55d3f8312dd166e424cb"
    )


def test_recovery():
    x = pd.read_csv("logs/archive.csv")
    a = pd.read_csv("../phase_03_empirical/DATA_MANIFEST.csv")
    assert x.sha256.isin(a.historical_hash).sum() == 1132


def test_match():
    q = pd.read_csv("logs/matching.csv").query("km==20 and h==3")
    assert q.records.tolist() == [10007, 1197, 17483]
    assert q.upperO.iloc[0] + q.upperA.iloc[0] < q.R.iloc[1]


def test_box():
    rng = np.random.default_rng(14)
    for _ in range(60):
        q = rng.normal(size=7)
        l = rng.normal(size=7)
        u = l + rng.random(7)
        v = np.array(list(itertools.product(*zip(l, u)))) @ q
        assert np.isclose(np.ptp(v), abs(q) @ (u - l))


def test_lens():
    rng = np.random.default_rng(13)
    for _ in range(300):
        x, y = rng.normal(size=(2, 7))
        R = np.linalg.norm(x - y)
        a, b = np.linalg.norm(x), np.linalg.norm(y)
        lo, hi, bad = sim.lens(x[0], y[0], R, a, b)
        assert not bad and lo <= 0 <= hi
        assert np.allclose([lo, hi], lens(x[0], y[0], 0.5, R, a, b))


def test_decision():
    q = pd.read_csv("MONTE_CARLO_RESULTS.csv", keep_default_na=False)
    assert q.id.nunique() == 14 and (q.n == 5000).all()
    assert np.allclose(q.wrong + q.correct + q.abstain + q.incompatible, 1)
    assert (q.wrong + q.coverage <= 1 + 1e-10).all()


def test_margins():
    q = pd.read_csv("PARTIAL_IDENTIFICATION_VALIDATION.csv")
    assert len(q) == 624 and q.lo4.isna().sum() == 78 and not q.outer_excludes.any()
    for k in ["lo", "hi"]:
        assert np.allclose(q[k + "4"], q["lens_" + k], equal_nan=True)


def test_transfer():
    q = pd.read_csv("CROSS_REGION_RESULTS.csv")
    r = q.query("support=='joint' and period=='all'")
    assert len(r) == 6 and np.isclose(r.D2 - r.D, 2 * r.G * r.projection).all()
    assert (r.days == 1096).all() and q.holm.notna().sum() == 2


def test_plates():
    for k in "ABCDEFGH":
        with Image.open("figures/" + k + ".png") as f:
            assert abs(f.info["dpi"][0] - 600) < 0.1
        assert (Path("figures") / (k + ".pdf")).read_bytes().startswith(b"%PDF")
        assert "<svg" in (Path("figures") / (k + ".svg")).read_text()


def test_cv():
    assert len(pd.read_csv("logs/cv.csv")) == 72
    assert len(pd.read_csv("logs/physics.csv")) == 288
