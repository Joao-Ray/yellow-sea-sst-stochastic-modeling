"""Numerical primal checks of selected analytic bounds."""
from itertools import product
import numpy as np
from scipy.optimize import linprog
from moments import coupling_interval, decision_threshold, guaranteed_correct, missing_field_bounds, tie_risk


def check_coupling():
    matrix = np.array([[1., 1.], [1., 9.]])
    A = [[1, 1, 1, 1], [0, 0, 1, 1], [0, 1, 0, 1]]
    for p, s in product([0., .1, .5, .83, 1.], repeat=2):
        lo, hi, _ = coupling_interval(p, s, matrix)
        lp = [sign * linprog(sign*matrix.ravel(), A_eq=A, b_eq=[1, p, s],
                            bounds=(0, None), method="highs").fun for sign in [1, -1]]
        np.testing.assert_allclose([lo, hi], lp)


def check_extremal_laws():
    for b, v in product([0., .04, .1, .3], [.0001, .002, .03, .4]):
        t = decision_threshold(.05, b, v)
        np.testing.assert_allclose(tie_risk(t, b, v), .05, atol=1e-10)
        t0 = t * (1+1e-8)
        if v >= b*(t0-b):
            x = np.array([-t0, 0, t0])
            s = (v+b*b)/t0**2
            p = np.array([(s-b/t0)/2, 1-s, (s+b/t0)/2])
        else:
            x = np.array([b-v/(t0-b), t0])
            s = v/(v+(t0-b)**2)
            p = np.array([1-s, s])
        assert (p >= 0).all()
        np.testing.assert_allclose([p.sum(), p @ x, p @ (x-b)**2], [1,b,v], atol=1e-12)
        np.testing.assert_allclose(p[abs(x)>t].sum(), .05, atol=1e-7)
        target = t + b + .2
        low = guaranteed_correct(target, t, b, v)
        m = target-b
        x = [t, m+v/(m-t)]
        np.testing.assert_allclose((1-low)*x[0]+low*x[1], m)


def check_mnar():
    lo, hi = missing_field_bounds([1, np.nan, np.nan], [2, -3, 4], [0,-1,-2], [2,1,3])
    vertices = [2-3*a+4*b for a,b in product([-1,1], [-2,3])]
    assert (lo, hi) == (min(vertices), max(vertices))


if __name__ == "__main__":
    check_coupling()
    check_extremal_laws()
    check_mnar()
    print("25 coupling LP pairs, 16 sharp risk/correct-declaration witnesses, and missing-cell vertices verified")
