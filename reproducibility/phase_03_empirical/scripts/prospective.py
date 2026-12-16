"""Offline operator entry point. Only live issues use the system clock."""

from pathlib import Path
import numpy as np, pandas as pd, sys, hashlib, json, os, subprocess, datetime as dt, io

D = Path(__file__).resolve().parents[1]
H = Path(os.environ.get("H", "/tmp/h"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def key(arr):
    return sha(np.ascontiguousarray(arr).tobytes())


def protocol():
    p = D / "PROSPECTIVE_PROTOCOL.json"
    if (
        sha(p.read_bytes())
        != (D / "PROSPECTIVE_PROTOCOL.sha256").read_text().split()[0]
    ):
        raise ValueError("protocol changed")
    return json.loads(p.read_text())


def prepare(path, cut, settings):
    raw = Path(path).read_bytes()
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        dates = pd.DatetimeIndex(z["d"])
        v = z["v"]
        if not dates.equals(pd.date_range("2010-01-01", cut)) or v.shape != (
            len(dates),
            651,
        ):
            raise ValueError("date support")
        if (
            not np.isfinite(v).all()
            or v.dtype != np.dtype("<f4")
            or np.min(v) < -3
            or np.max(v) > 40
        ):
            raise ValueError("SST")
        if (
            any(key(z[k]) != settings[k] for k in ["lat", "lon"])
            or key(v[dates.year <= 2019]) != settings["training"]
        ):
            raise ValueError("grid or training data")
    return v, sha(raw)


def predict(v, cut):
    import sklearn

    if sklearn.__version__ != "1.7.2" or np.__version__ != "2.1.3":
        raise ValueError("versions")
    rev = subprocess.check_output(
        ["git", "-C", str(H), "rev-parse", "HEAD"], text=True
    ).strip()
    if rev != protocol()["worktree"] or subprocess.check_output(
        ["git", "-C", str(H), "status", "--porcelain", "--untracked-files=no"]
    ):
        raise ValueError("historical source")
    sys.path.insert(0, str(H))
    from src.models.spatial_benchmarks import (
        load_spatial,
        project_modes,
        fit_trees,
        reconstruct,
    )

    sp = load_spatial(H / "paper/submission/results/spatial_parameters.json")
    dates = pd.date_range("2010-01-01", pd.Timestamp(cut) + pd.Timedelta(days=46))
    state = np.vstack([v, np.full((46, 651), np.nan, dtype="f4")])
    cycle, anom, scores = project_modes(state, dates, sp)
    tree = fit_trees(
        scores, dates, "2019-12-31", 46, [0, 1, 6, 13], 5, 0.5, 200, 20261010
    )
    y = reconstruct(cycle, anom, scores, tree.predict(scores, dates), sp, 46)
    a = np.stack([y[-1], sp.predict(state.astype(float), dates, 46)[-1]]).astype("<f4")
    if not np.isfinite(a).all():
        raise ValueError("incomplete")
    return a


def receipt(meta, now, cut, digest, freeze):
    seen = dt.datetime.fromisoformat(meta["received_utc"])
    if (
        seen.utcoffset() != dt.timedelta(0)
        or seen > now
        or seen.date() < cut
        or meta["state_sha256"] != digest
        or meta["version"] != "OISST v2.1 final"
        or not meta["release_evidence"]
        or meta["protocol_sha256"] != freeze
    ):
        raise ValueError("availability")


def live_window(now):
    if (
        now.year < 2027
        or now.hour != 18
        or now.minute >= 15
        or now.utcoffset() != dt.timedelta(0)
    ):
        raise ValueError("outside UTC issue window")


def issue(state, record, folder):
    now = dt.datetime.now(dt.timezone.utc)
    live_window(now)
    settings = protocol()
    day = now.date()
    cut = day - dt.timedelta(days=16)
    target = day + dt.timedelta(days=30)
    v, digest = prepare(state, cut, settings)
    evidence = json.loads(Path(record).read_text())
    freeze = sha((D / "PROSPECTIVE_PROTOCOL.json").read_bytes())
    receipt(evidence, now, cut, digest, freeze)
    out = Path(folder)
    out.mkdir(exist_ok=True, parents=True)
    prior = sorted(out.glob("????-??-??.npz"))
    if prior and (day - dt.date.fromisoformat(prior[0].stem)).days >= settings["days"]:
        raise ValueError("study closed")
    values = predict(v, cut)
    finish = dt.datetime.now(dt.timezone.utc)
    live_window(finish)
    if finish.date() != day:
        raise ValueError("late")
    manifest = dict(
        issue=finish.isoformat(),
        target=str(target),
        cutoff=str(cut),
        receipt=evidence,
        tree=key(values[0]),
        eof=key(values[1]),
        code=sha(Path(__file__).read_bytes()),
    )
    path = out / (str(day) + ".npz")
    with path.open("xb") as f:
        np.savez(f, Tree=values[0], EOF=values[1], record=json.dumps(manifest))
    print(path, sha(path.read_bytes()))


if __name__ == "__main__":
    issue(*sys.argv[1:])
