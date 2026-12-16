"""Run offline from the repository root, with no marine data downloads."""

from pathlib import Path
import sys, hashlib, datetime as dt
import numpy as np, pandas as pd, pytest
from src.statistics.partial_identification import lens, tie_radius
from src.statistics.bootstrap_inference import draws, hac
from src.statistics.covariance_models import space_time, check_psd
from src.data.preprocess import build_anomaly_table, regularize_and_fill

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prospective import protocol, receipt, live_window, prepare, key

D = Path(__file__).resolve().parents[1]
L = D / "logs"


def test_study_windows():
    q = protocol()
    assert q["days"] == 1095
    for stamp in ["2026-01-01T18:00:00+00:00", "2027-01-01T18:15:00+00:00"]:
        with pytest.raises(ValueError):
            live_window(dt.datetime.fromisoformat(stamp))
    now = dt.datetime.fromisoformat("2027-01-01T18:05:00+00:00")
    live_window(now)
    with pytest.raises(ValueError):
        receipt(
            dict(received_utc="2027-01-01T18:06:00+00:00"), now, now.date(), "x", "y"
        )


def test_input_after_cutoff(tmp_path):
    f = tmp_path / "test.npz"
    d = pd.date_range("2010-01-01", periods=4)
    x = np.zeros((4, 651), "f4")
    lat = np.arange(651)
    k = dict(training=key(x), lat=key(lat), lon=key(lat))
    np.savez(f, d=d.values, v=x, lat=lat, lon=lat)
    prepare(f, d[-1], k)
    with pytest.raises(ValueError):
        prepare(f, d[-2], k)
    with pytest.raises(ValueError):
        prepare(f, d[-1], dict(k, lat="wrong"))


def test_exploratory_gate():
    s = pd.Series([2.0, 5.0], index=pd.to_datetime(["2010-01-01", "2010-01-03"]))
    assert np.isnan(regularize_and_fill(s).sst_celsius.iloc[1])
    with pytest.raises(ValueError, match="exploratory"):
        build_anomaly_table(s, max_gap_days=1)


def test_dates_masks():
    d = pd.read_csv(D / "DELAY_SENSITIVITY_RESULTS.csv")
    assert len(d) == 840 and (d.age == d.h + d.delay).all()
    assert d.groupby(["era", "h", "product"]).n.nunique().max() == 1
    assert d.groupby(["era", "h", "delay", "product"])["rank"].sum().eq(36).all()
    x = pd.read_csv(L / "delay_daily.csv.gz")
    a = x.query("product=='A'").mse.notna().to_numpy()
    assert np.array_equal(a, x.query("product=='O_match'").mse.notna().to_numpy())
    assert x.groupby(["model", "product", "delay", "h"]).date.nunique().eq(1339).all()
    assert (
        x.assign(valid=x.mse.notna()).groupby(["product", "date"]).valid.nunique().max()
        == 1
    )


def test_months():
    x = pd.read_csv(D / "MONTHLY_RANKING_RESULTS.csv")
    assert len(x) == 1152
    assert x.groupby(["h", "month", "product"])["rank"].sum().eq(36).all()
    assert x.groupby(["h", "month", "product"]).days.nunique().eq(1).all()
    np.testing.assert_array_equal(
        x.query("product=='A'").days.values, x.query("product=='O_match'").days.values
    )


def test_bounds():
    x = pd.read_csv(D / "PARTIAL_IDENTIFICATION_RESULTS.csv")
    assert len(x) == 624 and (x.r_tie + 1e-10 >= x.r_min).all()
    assert x[x.ratio < 0.5].lens.eq("incompatible").all()
    for r in x[x.ratio >= 0.5].itertuples():
        assert r.lens_width <= r.intersection_width + 1e-10
        assert r.outer_lo <= r.lens_lo + 1e-9 and r.outer_hi >= r.lens_hi - 1e-9
        np.testing.assert_allclose(tie_radius(r.D_O, r.D_A, r.G, r.R), r.r_tie)
        scale = 1.8
        b = r.R * r.ratio * scale
        np.testing.assert_allclose(
            lens(r.D_O * scale**2, r.D_A * scale**2, r.G * scale, r.R * scale, b, b),
            np.array([r.lens_lo, r.lens_hi]) * scale**2,
            atol=1e-7,
        )


def test_third_center():
    x = pd.read_csv(L / "three.csv")
    assert (x.min3 + 1e-8 >= x.min2).all() and (x.tie3 + 1e-8 >= x.tie2).all()
    assert max(x.tie3_hi - x.tie3) < 1e-5


def test_duplicate_limit():
    assert lens(0, 0, 1, 0, 1, 2) == (-2, 2)
    assert tie_radius(0, 0, 0, 1) == 0.5


def test_fits():
    x = pd.read_csv(L / "kernels.csv")
    a = np.arange(12)
    dist = abs(a[:, None] - a) * 25.0
    lag = abs((a % 4)[:, None] - (a % 4))
    for r in x.query("model=='mix'").itertuples():
        check_psd(
            space_time(
                dist,
                lag,
                [
                    (r.sill * (1 - r.shape), r.km, r.rho, "exp"),
                    (r.sill * r.shape, r.km2, r.rho2, "exp"),
                ],
            )
            + np.eye(len(a)) * r.nugget
        )


def test_direct():
    x = (
        pd.read_csv(L / "delay_daily.csv.gz")
        .query("product=='A' and date<'2026' and delay==0 and h==30")
        .pivot(index="date", columns="model", values="mse")
    )
    v = (x.EOF - x.Tree).values
    r = (
        pd.read_csv(D / "DIRECT_MODEL_COMPARISON.csv")
        .query(
            "prod=='A' and subset=='all' and era=='dev' and method=='circular' and block==60"
        )
        .iloc[0]
    )
    np.testing.assert_allclose([np.nanmean(v), hac(v, 59)], [r.D, r.se], atol=2e-7)
    I = draws(len(v), 60, 1999, 3103)
    assert np.array_equal(I, draws(len(v), 60, 1999, 3103))
    np.testing.assert_allclose(
        np.quantile(np.nanmean(v[I], 1), [0.025, 0.975]), [r.lo, r.hi], atol=1e-6
    )
    h = pd.read_csv(L / "hypotheses.csv").sort_values("p")
    np.testing.assert_allclose(
        h.holm,
        np.minimum(1, np.maximum.accumulate(h.p.to_numpy() * np.arange(5, 0, -1))),
    )


def test_artifacts():
    for k in ["configs/HYPOTHESES.md", "PROSPECTIVE_PROTOCOL.json"]:
        a = D / k
        assert (
            a.with_suffix(".sha256").read_text().split()[0]
            == hashlib.sha256(a.read_bytes()).hexdigest()
        )
    for i in range(1, 20):
        for ext, magic in [("png", b"\x89PNG"), ("pdf", b"%PDF"), ("svg", b"<?xml")]:
            assert (D / "figures" / f"{i:02d}.{ext}").read_bytes().startswith(magic)
