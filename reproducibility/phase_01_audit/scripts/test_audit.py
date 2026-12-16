import pytest, os, sys
from pathlib import Path

if (
    not os.environ.get("H") or not Path(os.environ["H"], "src/validation.py").exists()
    or not Path("/tmp/sst-samples/cube.npz").exists()
):
    pytest.skip(
        "Run the optional Phase 1 audit data pipeline first", allow_module_level=True
    )
sys.path.insert(0, os.environ.get("H", "/tmp/h"))
from core import *
from src.models.process_transfer import feature_matrix, fit_increment
from src.evaluation.publication_stats import loss_components
from src.evaluation.metrics import regression_metrics
from src.models.spatial_benchmarks import tree_features
from PIL import Image
import pytest

q = np.load(cache / "cube.npz")
d = pd.DatetimeIndex(q["d"])
v = q["v"]
s = pd.Series(q["s"], index=d)


def test_calendar():
    assert d.equals(pd.date_range("2010-01-01", "2026-08-31")) and not d.has_duplicates


def test_integrity():
    assert np.isfinite(v).all() and v.shape == (6087, 651)
    assert np.allclose(v.astype(float) @ q["w"], s, atol=1e-10, rtol=0)


def test_coordinates():
    for date in ["2023-01-01", "2026-02-05"]:
        with np.load(cache / (date + ".npz")) as z:
            for k in ["lat", "lon"]:
                np.testing.assert_array_equal(z[k], f["spatial_mask"][k])
                np.testing.assert_array_equal(np.diff(z[k]), 0.25)


def test_calibration_test_isolation():
    alt = s.copy()
    alt.loc["2023":] += 20
    fit = lambda x: freeze_models(x, f["design"], read(H / "configs/research.json"))
    assert fit(s) == fit(alt)


def test_eof_training_and_selection():
    x = v[:, :15].astype(float)
    w = q["w"][:15]
    small = dict(cfg, spatial_ranks=[3], ar_orders=[1])
    old, score = fit_spatial_candidates(x, d, w, small)
    x[d.year >= 2022] += 20
    new, again = fit_spatial_candidates(x, d, w, small)
    np.testing.assert_array_equal(old.basis, new.basis)
    pd.testing.assert_frame_equal(score, again)


@pytest.mark.parametrize("h", [1, 7, 30])
def test_no_future(h):
    i = d.get_loc("2024-07-15")
    alt = s.copy()
    alt.iloc[i - h + 1 :] += 50
    before = frozen_means(s, f, h)
    after = frozen_means(alt, f, h)
    for key, a in before.items():
        assert a.iloc[i] == after[key].iloc[i]
    weather = pd.read_csv(
        cache / "yellow_bohai_forcing.csv", index_col=0, parse_dates=True
    )
    other = weather.copy()
    other.iloc[i - h :] += 20
    x, o = feature_matrix(s.loc[:"2025"], weather, h, "sst_heat_wind")
    y, p = feature_matrix(alt.loc[:"2025"], other, h, "sst_heat_wind")
    np.testing.assert_allclose(x.iloc[i], y.iloc[i], rtol=0, atol=1e-12)
    assert o.iloc[i] == p.iloc[i] == s.iloc[i - h]
    a = v[:, :3].astype(float)
    b = a.copy()
    b[i - h + 1 :] += 10
    features = lambda z: tree_features(z, d, h, [0, 1, 6, 13])[i]
    np.testing.assert_array_equal(features(a), features(b))
    var = fit_var(a[:3000], 1, 0.0001)
    np.testing.assert_array_equal(var.predict(a, h)[i], var.predict(b, h)[i])
    sp = load_spatial(P / "submission/results/spatial_parameters.json")
    u = v.astype(float)
    orig = sp.predict(u, d, h)[i]
    u[i - h + 1 :] += 10
    np.testing.assert_array_equal(sp.predict(u, d, h)[i], orig)


def test_training_scaler_and_seed():
    x, o = feature_matrix(s, None, 7, "sst")

    def fit():
        return fit_increment(x, o, s, "trees", 5, "2019-12-31", 20261016, 8)

    a = fit()
    x.loc["2020":] += 50
    b = fit()
    np.testing.assert_array_equal(a.mean, b.mean)
    np.testing.assert_array_equal(a.scale, b.scale)
    np.testing.assert_allclose(a.predict(x, o), b.predict(x, o), atol=1e-12, rtol=0)


def test_metrics_and_identity():
    z = regression_metrics([0, 0], [3, 4])
    assert z["rmse"] == np.sqrt(12.5) and z["mae"] == 3.5
    a, b, c = v[:3].astype(float)
    w = q["w"]
    out = loss_components(a, b, c, w)
    assert (
        abs(out["identity_error"]) < 1e-12
        and abs(out["external_mse"] - w @ ((a - c) ** 2)) < 1e-12
    )
    assert (
        abs(out["external_spatial_error_variance"] - w @ ((a - c - w @ (a - c)) ** 2))
        < 1e-12
    )


def test_blocks():
    a = s.iloc[-365:].copy()
    a.iloc[30:45] = np.nan
    res = paired_block_inference(a * a, 1 + a * a, 30, 200, 31)
    assert res == paired_block_inference(a * a, 1 + a * a, 30, 200, 31)
    assert np.isclose(res["mean_loss_advantage"], 1)
    with pytest.raises(ValueError):
        paired_block_inference(a, a.iloc[1:], 30, 200, 31)


def test_figures():
    imgs = list((A / "figures").glob("*.png"))
    assert len(imgs) >= 17
    for p in imgs:
        with Image.open(p) as im:
            assert im.width > 800
            im.verify()


def test_issue_vintage():
    pytest.skip("Historical release snapshots absent")


def test_original_pdf():
    pdf = A.parents[1] / "paper/Yellow-Bohai-SST-Figure-Revision.pdf"
    if not pdf.exists():
        pytest.skip("Original PDF absent")
    assert (
        hashlib.sha256(pdf.read_bytes()).hexdigest()
        == "bdda5877119b35b58b14412a4992ad9f55516d0108ce6d371fe7f1a5d6281472"
    )


def test_historical_and_direct_calendar_alignment():
    a = pd.read_csv(P / "confirmation/results/coverage.csv")
    assert not a.duplicated(["date", "pass"]).any()
    for year in ["2023", "2026"]:
        actual = pd.read_csv(L / ("coverage" + year + ".csv")).query("domain=='source'")
        match = actual.merge(
            a,
            left_on=["date", "passage"],
            right_on=["date", "pass"],
            validate="one_to_one",
        )
        assert len(match) == len(actual)
        assert (match.n == match.n_cells).all()
        np.testing.assert_allclose(
            match.weight, match.valid_weight_fraction, rtol=0, atol=1e-12
        )


def test_interval_against_calibration():
    for h in [1, 7, 30]:
        for k, p in frozen_means(s, f, h).items():
            err = abs(p - s).loc["2022"]
            assert len(err) == 365
            assert np.isclose(
                sorted(err)[347],
                f["interval_radii"][f"{h}/{k}"]["radius_celsius"],
                rtol=0,
                atol=2e-5,
            )


def test_age_duplicate_information():
    x = pd.read_csv(L / "age.csv")
    assert len(x) == 90
    for _, g in x.groupby(["period", "reference"]):
        assert (g.h + g.delay).nunique() == 14
        assert g.groupby(g.h + g.delay).rmse.nunique().max() == 1
