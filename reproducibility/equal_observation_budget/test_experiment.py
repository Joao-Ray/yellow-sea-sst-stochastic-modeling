"""Synthetic checks of the algebra, order and failure detection."""
from itertools import combinations, product
import unittest
import numpy as np
from experiment import exact_path


def trajectory(q, mid, lo, hi, truth, order):
    return exact_path(q, mid, lo, hi, np.asarray(order), lambda i: truth[i], 1e-10)


class EqualBudgetTests(unittest.TestCase):
    def test_exact_endpoints_and_top_k_width(self):
        q = np.array([2.3, -1.5, 0.0, 4.0])
        mid = np.array([11.0, 8.0, 10.0, 13.0])
        lo = np.array([8.0, 7.0, 6.0, 5.0])
        hi = np.array([12.0, 11.0, 10.0, 9.0])
        y = (lo + hi) / 2
        ranked = np.argsort(-abs(q) * (hi - lo), kind="stable")
        a, b, _, _ = trajectory(q, mid, lo, hi, y, ranked)
        for n in range(len(q) + 1):
            for reveal in combinations(range(len(q)), n):
                unseen = [j for j in range(len(q)) if j not in reveal]
                values = []
                for corners in product(*[(lo[j], hi[j]) for j in unseen]):
                    target = y.copy()
                    target[unseen] = corners
                    values.append(q @ (mid - target))
                self.assertLessEqual(b[n] - a[n], max(values) - min(values) + 1e-10)
                if set(reveal) == set(ranked[:n]):
                    np.testing.assert_allclose([a[n], b[n]], [min(values), max(values)])
                    self.assertLessEqual(a[n] - 1e-10, q @ (mid - y))
                    self.assertGreaterEqual(b[n] + 1e-10, q @ (mid - y))

    def test_narrower_need_not_declare_earlier(self):
        q, mid, lo, hi = [4, 2], [0.75, 0], [-1, -1], [1, 1]
        a, b, c, _ = trajectory(q, mid, lo, hi, [1, -1], [0, 1])
        x, y, other, _ = trajectory(q, mid, lo, hi, [1, -1], [1, 0])
        self.assertLess(b[1] - a[1], y[1] - x[1])
        self.assertEqual((c[1], other[1], c[-1]), (0, 1, 1))

    def test_unseen_violation_can_reverse_valid_looking_sign(self):
        q, mid, lo, hi = [4, 2], [0.75, 0], [-1, -1], [1, 1]
        _, _, sign, seen_violations = trajectory(q, mid, lo, hi, [2, -1], [1, 0])
        self.assertEqual((sign[1], sign[2], seen_violations[1], seen_violations[2]), (1, -1, 0, 1))
        _, _, guarded, flag = trajectory(q, mid, lo, hi, [2, -1], [0, 1])
        self.assertEqual((flag[1], guarded[1], guarded[-1]), (1, 0, -1))

    def test_read_order(self):
        reads = []

        def fetch(i):
            reads.append(i)
            return float(i)

        exact_path([1, -1], [0, 0], [-3, -3], [35, 35], np.array([1, 0]), fetch, 1e-10)
        self.assertEqual(reads, [1, 0])


if __name__ == "__main__":
    unittest.main()

