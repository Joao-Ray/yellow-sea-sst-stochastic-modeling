import csv
import json
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image


def test_daily_accounting():
    q = pd.read_csv("results/daily.csv")
    assert q.scenario.nunique() == 8
    assert len(q) == 52 and (q.n == 1600).all()
    assert np.allclose(q.wrong + q.correct + q.abstain, 1)
    assert np.all(q.coverage + q.wrong <= 1 + 1e-9)
    expected = {"Naive": 0.753125, "HAC59": 0.12125, "Batch91": 0.0625}
    rows = q[q.scenario == "persistent_null"].set_index("method")
    for k, v in expected.items():
        assert np.isclose(rows.loc[k, "wrong"], v)


def test_common_models_and_projection():
    q = pd.read_csv("results/regions.csv")
    rows = q[q.support == "OISST"]
    assert rows.cells.unique().tolist() == [651, 36, 49] and (rows.days == 1096).all()
    assert set(q.aging) == {0, 16} and len(q) == 42
    r = rows[rows.region == "Yellow–Bohai"].pivot(
        index="aging", columns="mode", values="D"
    )
    assert np.allclose(r.local, r.scaled)
    t = q[q.support == "OSTIA-common"]
    assert (abs(t.D - t.D_alt) <= 2 * t.G * t.R + 1e-9).all()


def test_negative_anchor_and_event_results():
    a = pd.read_csv("results/anchor_transport.csv")
    assert len(a) == 9 and (a.budget_sum < a.held_span).all()
    q = pd.read_csv("results/intervals.csv").pivot(index="event", columns="method")
    assert (
        q.loc["all", ("interval_score", "adaptive")]
        < q.loc["all", ("interval_score", "fixed")]
    )
    assert (
        q.loc["cold", ("coverage", "adaptive")] < q.loc["cold", ("coverage", "fixed")]
    )


def test_box_bound_matches_linear_program():
    q = pd.read_csv("results/geometry_checks.csv")
    assert np.allclose(q.formula_width, q.LP_width)


def test_plate_formats_and_figure_arrays():
    assert len(json.loads(Path("CAPTIONS.json").read_text())) == 9
    for i in range(1, 10):
        base = f"figures/Figure_{i}"
        assert Path(base + ".pdf").read_bytes().startswith(b"%PDF")
        assert b"<svg" in Path(base + ".svg").read_bytes()[:1024]
        with Image.open(base + ".png") as img:
            assert abs(img.info["dpi"][0] - 600) < 0.2
            img.verify()
        src = Path(f"source_data/Figure_{i}.npz")
        with np.load(src, allow_pickle=False) as arrays:
            assert arrays.files
            assert all(arrays[key].dtype.kind in "biufc" for key in arrays.files)


def test_evidence_paths():
    records = list(csv.DictReader(open("EVIDENCE_MATRIX.csv")))
    assert len(records) == 35
    for row in records:
        assert Path(row["evidence"]).exists()
