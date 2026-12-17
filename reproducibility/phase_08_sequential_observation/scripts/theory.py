"""Exact small-design certificate and optimal-recovery two-state LP."""
from functools import lru_cache
from itertools import combinations, product
from math import inf
from pathlib import Path
import json

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import bmat, csr_matrix, vstack

PHASE = Path(__file__).resolve().parents[1]


def finite_design(states, actions, costs, outcomes):
    labels = [int(row[-1]) for row in states]

    @lru_cache(None)
    def solve(cell, available):
        if len({labels[i] for i in cell}) == 1:
            return 0, None, {}
        best = (inf, None, {})
        for a in available:
            cells = {}
            for i in cell:
                for y in outcomes[i][a]:
                    cells.setdefault(y, []).append(i)
            remaining = tuple(j for j in available if j != a)
            children = {y: solve(tuple(ids), remaining) for y, ids in cells.items()}
            cost = costs[a] + max(child[0] for child in children.values())
            if cost < best[0]:
                best = cost, actions[a], children
        return best

    def separates(indices):
        by_outcome = {}
        for i, label in enumerate(labels):
            for y in product(*(outcomes[i][a] for a in indices)):
                if y in by_outcome and by_outcome[y] != label:
                    return False
                by_outcome[y] = label
        return True

    fixed = min((sum(costs[a] for a in ix), tuple(actions[a] for a in ix))
                for k in range(len(actions)+1) for ix in combinations(range(len(actions)), k)
                if separates(ix))
    return solve(tuple(range(len(states))), tuple(range(len(actions)))), fixed


def width_lp(score, bounds, constraints, cap, h, noise):
    z = csr_matrix(constraints)
    h = csr_matrix(h)
    joint = vstack([bmat([[z, None], [None, z]]), bmat([[h, -h], [-h, h]])]).tocsr()
    rhs = np.r_[cap, cap, 2*np.asarray(noise), 2*np.asarray(noise)]
    result = linprog(np.r_[-score, score], A_ub=joint, b_ub=rhs,
                     bounds=bounds + bounds, method="highs")
    if not result.success:
        raise ValueError(result.message)
    return -result.fun


def run():
    states = [(r,l,h,l if r == -1 else h) for r,l,h in product((-1,1), repeat=3)]
    costs = [1,2,3,7]
    actions = ["regime","left","right","direct"]
    choices = [[(value,) for value in row] for row in states]
    adaptive, static = finite_design(states, actions, costs, choices)
    missing = [[("missing",), *row[1:]] for row in choices]
    missing_adapt, missing_fixed = finite_design(states, actions, costs, missing)
    assert adaptive[0] == 4 and static[0] == 6
    assert missing_adapt[0] == 7 and missing_fixed[0] == 7
    score = np.array([1.,-1.])
    caps = np.array([1.,1.])
    mat = np.array([[1.,-1.],[-1.,1.]])
    box = [(0,2),(0,2)]
    np.testing.assert_allclose(width_lp(score, box, mat, caps, [[1,1]], [0]), 2)
    np.testing.assert_allclose(width_lp(score, box, mat, caps, [[1,-1]], [.25]), .5)
    np.testing.assert_allclose(width_lp(score, box, mat, caps, [[1,-1]], [0]), 0)
    np.testing.assert_allclose(width_lp(score, box, mat, caps, [[1,-1]], [.5]), 1)
    out = {"actions": actions, "cost": costs, "states": states, "adaptive": adaptive,
           "best_fixed": static, "adaptive_when_regime_always_missing": missing_adapt,
           "best_fixed_when_regime_always_missing": missing_fixed,
           "modulus_cases": {"common_sum":2,"difference_noise_0.25":.5,"exact_difference":0,
                             "difference_noise_0.5":1}}
    (PHASE/"results/exact_design.json").write_text(json.dumps(out,indent=2)+"\n")
    print("Exact design (adaptive/static/missing):",adaptive[0],static[0],missing_adapt[0])
    print("Checked four sharp two-state linear programs")


if __name__ == "__main__":
    run()
