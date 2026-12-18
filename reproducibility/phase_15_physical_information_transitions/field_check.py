"""Offline planning and integrity checks. --refresh only queries catalogue pages."""
import hashlib
from pathlib import Path
import re
import sys
import subprocess
import csv
import numpy as np
from scipy.stats import binom

base = Path(__file__).resolve().parent
protocol = base.parent / "phase_13_physics_sequential_validation/PROTOCOL.md"
assert hashlib.sha256(protocol.read_bytes()).hexdigest() == "70540d4fd989436eebf936db2f4294d1d4e7d55dec6e009e901849badf76fd6a"

with (base / "field_prices.csv").open() as f:
    for row in csv.DictReader(f):
        assert row["usd"] in {"205", "215", "1150"}
        if "--refresh" in sys.argv:
            raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "30", row["url"]])
            assert row["sku"].encode() in raw
            match = re.search(rb'"without_tax":\{"formatted":"[^"]*","value":([.0-9]+),"currency":"USD"', raw)
            if match is None:
                raise ValueError("catalogue schema changed")
            print(row["sku"], float(match[1]), "same price", float(match[1]) == float(row["usd"]),
                  "same HTML", hashlib.sha256(raw).hexdigest() == row["sha256"])

n = np.arange(1, 2001)
a = .05 / 20
for q, p, expected in [(.05, .01, 446), (.20, .10, 331), (.20, .15, 1529)]:
    k = binom.ppf(a, n, q).astype(int) - 1
    k += binom.cdf(k+1, n, q) <= a
    assert np.all(binom.cdf(k, n, q) <= a)
    assert np.all(binom.cdf(k+1, n, q) > a)
    power = binom.cdf(k, n, p)
    i = np.flatnonzero(power >= .99)[0]
    assert n[i] == expected
    print("null failure rate, alternative, first n, k, power", q, p, n[i], k[i], power[i])
    j = max(expected, 446) - 1
    assert power[j] >= .99
    print("at joint design", n[j], k[j], power[j])
print("zero-error upper limit at 12", 1-a**(1/12))
# Fixed accrual for >=.80 unconditional joint success via an explicit union bound.
# Charge <= .01 to 12 count deficits, then bound 12 wrong + 8 missed tests.
for N, target, miss in [(7327, 446, .1), (23577, 1529, .15)]:
    tail = binom.cdf(target-1, N, .07)
    assert tail <= .01/12 < binom.cdf(target-1, N-1, .07)
    fail = 12*tail + 12*binom.sf(binom.ppf(a, target, .05)-1, target, .01)
    fail += 8*binom.sf(binom.ppf(a, target, .20)-1, target, miss)
    assert fail < .20
    print("attempts per area, lower bound", N, 1-fail)
