from pathlib import Path
from itertools import product
import os
import hashlib
import sys
import xml.etree.ElementTree as etree

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from PIL import Image

PHASE = Path(__file__).resolve().parents[1]
RESULTS = PHASE / "results"
sys.path.insert(0, str(PHASE / "scripts"))
from identification import conditional_contrast, contrast_estimable


def result(name):
    return pd.read_csv(RESULTS / (name + ".csv"))


def test_state_interval_against_linear_program():
    rng = np.random.default_rng(60918)
    for _ in range(50):
        delta = rng.normal(size=4)
        G = rng.uniform(0, 1, 4)
        r = rng.uniform(0, 2, 4)
        w = rng.dirichlet(np.ones(4))
        coef = 2 * w * G
        ranges = list(zip(-r, r))
        expected = w @ delta + np.array(
            [linprog(coef, bounds=ranges).fun, -linprog(-coef, bounds=ranges).fun]
        )
        np.testing.assert_allclose(conditional_contrast(delta, G, r, w), expected)
        k = 2.5
        np.testing.assert_allclose(
            conditional_contrast(k * k * delta, k * G, k * r, w), expected * k * k
        )


def test_null_direction():
    # Each sensor measures temperature plus a common additive bias.
    L = np.array([[1, 0, 1], [0, 1, 1], [1, 0, 1]])
    assert not contrast_estimable(L, [1, 0, 0])[0]
    assert contrast_estimable(L, [1, -1, 0])[0]
    assert contrast_estimable(np.vstack([L, [1, 0, 0]]), [1, 0, 0])[0]


def test_anchor_falsification_and_not_all_holdouts():
    q = result("anchor_holdouts")
    assert len(q) == 15
    r = q.query("fold=='original'").iloc[0]
    np.testing.assert_allclose(
        [r.R, r.rO + r.rA, r.excess],
        [3.0660334573, 2.401465949, 0.6645675083],
        atol=1e-9,
    )
    assert r.cal_records == 10007 and r.hold_records == 1197
    assert (q.query("fold!='original'").excess < 0).all()
    assert result("argo_metadata").assimilation_exclusion.eq(False).all()
    assert result("tao_mooring").qc_1_or_2.iloc[0] == 451


def test_phase_diagram_calibration_and_direction():
    q = result("phase_diagram")
    assert len(q) == 576
    assert np.max(abs(q.flip - q.analytic_flip)) < 0.075
    assert ((q.regime == "incompatible") == (q.feasible_ratio < 1)).all()
    np.testing.assert_allclose(q.wrong + q.correct + q.undecided, 1)
    s = result("synthetic_budget")
    assert (s.compatibility == 1).all()
    assert (
        s.query(
            "scenario=='independent' and evaluation=='conditional_shift'"
        ).compliance.iloc[0]
        < 0.02
    )


def test_negative_results_survive():
    r = result("empirical_diagram")
    assert (r.r_min <= r.r_tie).all()
    assert (r.query("region=='Yellow–Bohai'").outer_lo <= 0).all()
    assert (r.query("region=='Yellow–Bohai'").outer_hi >= 0).all()
    i = result("inference")
    assert len(i) == 128
    np.testing.assert_allclose(i.correct + i.wrong + i.no_decision, 1.0)
    assert (i.coverage + i.wrong <= 1 + 1e-12).all()
    r = i.query("D==0 and scenario=='persistent'").set_index("method")
    assert r.loc["fixed_b_reference", "wrong"] < 0.06 < r.loc["HAC", "wrong"]


def test_area_and_calendar_alignment():
    a = result("cross_region")
    assert len(a) == 24 and (a.days == 1096).all() and (a.cells == 36).all()
    np.testing.assert_allclose(a.p_holm.dropna(), [0.178, 0.178])
    q = a.query("support=='paired'")
    assert (abs(q.D - q.D_alt) <= 2 * q.G * q.R).all()
    assert (q.r_min <= q.r_tie).all()
    d = result("region_daily")
    assert d.groupby(["region", "mode", "age", "support"]).date.nunique().eq(1096).all()
    assert d.n_cells.eq(36).all()


def test_thermodynamic_accounting():
    x = result("heat_budget")
    assert x.month.nunique() == 34 and x.cells.min() > 0
    np.testing.assert_allclose(
        x.storage - x.advection - x.surface_flux, x.residual_proxy, atol=1e-13
    )
    assert (x.proxy_min <= x.residual_proxy).all() and (
        x.residual_proxy <= x.proxy_max
    ).all()


def test_extreme_calibration_protocol():
    x = result("extreme_intervals")
    assert set(x.climate) == {"1991-2020"}
    assert len(x) == 72
    assert x.coverage.between(0, 1).all()
    assert x.query("year==2025 and group=='cold'").cell_days.eq(3991).all()
    r = x.query("year==2025 and group=='cold'").set_index("method")
    assert r.loc["block14max", "coverage"] > r.loc["fixed", "coverage"]
    assert r.loc["block14max", "score"] > r.loc["fixed", "score"]
    assert set(result("short_climatology_sensitivity").climate) == {"2010-2019"}


def test_cost_and_network_layout():
    n = result("network_layout")
    assert n.groupby(["method", "trial"]).cost.sum().eq(30).all()
    q = result("network")
    np.testing.assert_allclose(q.correct + q.wrong + q.abstain, 1)
    r = q.query("method=='uncertainty'").set_index("law")
    assert r.loc["design", "coverage"] > r.loc["persistent_biased", "coverage"]


def test_source_docs_and_figures():
    for row in pd.read_csv(PHASE / "CLAIM_EVIDENCE_MATRIX.csv").itertuples():
        assert (PHASE / row.evidence).is_file(), row
    captions = pd.read_csv(PHASE / "figures/CAPTIONS.csv")
    assert len(captions) == 8
    for row in captions.itertuples():
        for k in row.source.split("; "):
            assert (PHASE / "results" / k).is_file()
        p = PHASE / "figures" / f"Figure_{row.figure}"
        assert p.with_suffix(".pdf").read_bytes().startswith(b"%PDF")
        etree.parse(p.with_suffix(".svg"))
        with Image.open(p.with_suffix(".png")) as im:
            assert abs(im.info["dpi"][0] - 360) < 0.2
            im.verify()
    for k in ["FINAL_PHASE_06_REPORT.pdf", "MANUSCRIPT.pdf"]:
        assert (PHASE / k).read_bytes().startswith(b"%PDF")


def test_frozen_protocol():
    digest, p = (PHASE / "configs/PROTOCOL.sha256").read_text().split()
    assert hashlib.sha256((PHASE.parents[1] / p).read_bytes()).hexdigest() == digest
