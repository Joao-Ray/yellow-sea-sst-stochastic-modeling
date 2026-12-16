import numpy as np
import pytest
from src.statistics.partial_identification import lens, tie_radius, expected_bounds


def test_touch():
    assert lens(1, -1, 1, 1, 0.5, 0.5) == (0, 0)
    assert lens(1, 1, 2, 0, 1, 2) == (-3, 5)
    assert lens(0, 0, 0, 1, 2, 3) == (0, 0)
    assert lens(1, 1, 1, 1, 4, 1) == (-1, 3)
    assert tie_radius(1, -1, 1, 1) == 0.5
    with pytest.raises(ValueError):
        lens(1, 1, 1, 3, 1, 1)
    with pytest.raises(ValueError):
        lens(1, -2, 1, 1, 1, 1)


def test_projection():
    assert np.allclose(lens(1, 1, 1, 2, 2, 2), [1 - 2 * np.sqrt(3), 1 + 2 * np.sqrt(3)])
    assert np.isclose(tie_radius(1, 1, 1, 2), np.hypot(0.5, 1))
    assert expected_bounds(2, [1, -2], [0.1, 0.1], [0.1, 0.2]) == pytest.approx(
        (1.4, 2.4)
    )


def test_critical_budget():
    for row in [(1, 2, 3, 4), (2, -1, 3, 4), (2, 2, 2, 1), (-2, -3, 1, 0.5)]:
        r = tie_radius(*row)
        lo, hi = lens(*row, r, r)
        assert lo <= 1e-10 and hi >= -1e-10
        if r > row[-1] / 2 + 1e-5:
            a, b = lens(*row, r - 1e-6, r - 1e-6)
            assert a * b > 0


from src.statistics.partial_identification import dual_budget, outer_interval


def test_dual():
    for d0, d1, G, R in [
        (1, -1, 1, 1),
        (2, 2, 1, 1),
        (-3, -1, 2, 1),
        (0.12, 1.4, 1, 2),
    ]:
        for tie in [True, False]:
            lo, hi = dual_budget([d0, d1], [[0, R], [R, 0]], G, tie)
            exact = tie_radius(d0, d1, G, R) if tie else R / 2
            assert lo - 1e-10 <= exact**2 <= hi + 1e-10 and hi - lo < 1e-6
        stats = np.array([d0, d1, G * G, R * R])
        l, h = outer_interval(stats - 0.01, stats + 0.01, R, R)
        a, b = lens(d0, d1, G, R, R, R)
        assert l <= a <= b <= h


def test_three():
    # Unit equilateral triangle in the tie plane, common signed normal distance 1.
    R = 1 - np.eye(3)
    assert dual_budget([2] * 3, R, 1) == pytest.approx((4 / 3, 4 / 3))
    with pytest.raises(ValueError):
        dual_budget([2, 3, 8], R, 1)
