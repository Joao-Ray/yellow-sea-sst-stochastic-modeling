from pathlib import Path
import numpy as np, pandas as pd, json, hashlib, sys, os

D = Path(__file__).resolve().parents[1]
R = D.parents[1]
A, B = D.parent / "phase_01_audit", D.parent / "phase_02_theory"
C = Path("/tmp/sst-samples")
P = Path("/tmp/p3")
P.mkdir(exist_ok=True)
H = Path(os.getenv("H", "/tmp/h"))
L = D / "logs"
z = np.load(C / "phase2_fields.npz")
dates = pd.DatetimeIndex(z["date"])
O, S, w, lat, lon = [z[k] for k in ["O", "A", "w", "lat", "lon"]]
mask = np.isfinite(S)
cover = mask @ w
ok = cover > 0
W = mask * w / np.where(ok, cover, 1)[:, None]
mods = ["Persistence", "AP", "GridAR1", "EOF", "VAR", "Ridge", "Tree", "Clim"]
leads = [1, 7, 30]
lags = [0, 1, 7, 14, 16]
seas = np.array(["DJF", "MAM", "JJA", "SON"])[dates.month % 12 // 3]
dev = dates.year < 2026


def forecasts(h, cal=False):
    f = np.load(P / f"f{h}.npz")
    return {k: f[k].astype(float)[0 if cal else -len(O) :] for k in mods}


def save(rows, name):
    d = pd.DataFrame(rows)
    d.to_csv((D if name.isupper() else L) / (name + ".csv"), index=False)
    print(name, len(d), flush=True)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text())


def daily(x, weights=W):
    return np.where(weights.sum(1) > 0, (np.nan_to_num(x) * weights).sum(1), np.nan)
