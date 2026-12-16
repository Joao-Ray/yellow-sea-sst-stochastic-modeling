from pathlib import Path
from hashlib import sha256
import os
import numpy as np
import pandas as pd

PHASE = Path(__file__).resolve().parents[1]
REPO = PHASE.parents[1]
RESULTS = PHASE / "results"
LOGS = PHASE / "logs"
CACHE = Path(os.environ.get("SST6_CACHE", "/workspace/sst-phase6-cache"))
PHASE3_CACHE = Path(os.environ.get("SST3_CACHE", "/tmp/p3"))
SAMPLE = Path(os.environ.get("SST_SAMPLE", "/tmp/sst-samples"))


def save(rows, filename):
    result = pd.DataFrame(rows)
    result.to_csv(RESULTS / (filename + ".csv"), index=False)
    print(filename, len(result), flush=True)
    return result


def hashfile(path):
    with path.open("rb") as stream:
        from hashlib import file_digest

        return file_digest(stream, "sha256").hexdigest()


def regional(field, weight):
    effective = weight * np.isfinite(field)
    denominator = effective.sum(axis=-1)
    return np.divide(
        (np.nan_to_num(field) * effective).sum(axis=-1),
        denominator,
        out=np.full(denominator.shape, np.nan),
        where=denominator > 0,
    )
