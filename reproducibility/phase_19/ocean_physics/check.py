"""Independently solve the two-tracer mismatch programs from exported casts."""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import linprog

root = Path(__file__).resolve().parent
with (root/'casts.csv').open() as f:
    casts = {r['cycle']:r for r in csv.DictReader(f)}
with (root/'pairs.csv').open() as f:
    pairs = [r for r in csv.DictReader(f) if r['epsilon_min']]
errors = []
for row in pairs:
    depth = row['bottom_dbar']
    x,y = [np.array([float(casts[row[k]]['T'+depth]),
                     10*float(casts[row[k]]['S'+depth])]) for k in ('start','end')]
    # Variables are retention and nonnegative discrepancy.
    result = linprog([0,1], A_ub=np.column_stack([np.r_[x,-x],-np.ones(4)]),
                     b_ub=np.r_[y,-y], bounds=[(0,1),(0,None)], method='highs')
    assert result.success
    errors.append(abs(result.fun-float(row['epsilon_min'])))
assert len(errors)==98 and max(errors)<1e-10
print('Minimum discrepancy LP cross-check',len(errors),'maximum error',max(errors))
