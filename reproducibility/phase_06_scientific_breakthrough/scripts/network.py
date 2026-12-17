"""Finite Gaussian observing-system simulation with six comparisons at equal cost."""

from common import *
from scipy.linalg import solve
from scipy.stats import norm

rng = np.random.default_rng(94001)
x = np.arange(12) * 35.0
t = np.arange(10)
N = len(x) * len(t)
positions = np.tile(x, len(t))
timesteps = np.repeat(t, len(x))
space = np.abs(positions[:, None] - positions)
time = np.abs(timesteps[:, None] - timesteps)
front = np.exp(-0.5 * ((positions - 185) / 55) ** 2)
shallow = np.exp(-0.5 * ((positions - 55) / 75) ** 2)
contrast = (0.30 + front + 0.6 * shallow) * (1.0 + 0.3 * np.sin(timesteps * 0.7))
contrast /= contrast.sum()
candidates = [
    (i, depth, freq)
    for i in range(len(x))
    for depth in ["surface", "subsurface"]
    for freq in [1, 2]
]
budget = 30


def candidate(item):
    i, depth, freq = item
    days = np.arange(0, len(t), freq)
    j = len(x) * days + i
    rows = np.zeros((len(j), N))
    rows[np.arange(len(j)), j] = 1
    cost = len(j) * (1 if depth == "surface" else 2)
    return rows, j, cost, depth == "subsurface"


def ops(items):
    if not items:
        return np.zeros((0, N)), np.array([], int), np.array([], bool), 0
    packed = [candidate(item) for item in items]
    return (
        np.concatenate([x[0] for x in packed]),
        np.concatenate([x[1] for x in packed]),
        np.concatenate([np.repeat(x[3], len(x[1])) for x in packed]),
        sum(x[2] for x in packed),
    )


def geometry(items, K, vertical, shared):
    rows, ids, deep, cost = ops(items)
    factor = np.where(deep, vertical, 1.0)
    h = rows * factor[:, None]
    R = np.diag(np.where(deep, 0.28, 0.12) ** 2)
    # Common calibration offset within sensor type.
    R += shared**2 * (deep[:, None] == deep)
    return h, R, cost


base = np.exp(-space / 110 - time / 2.8)
K = base * (1 + 0.5 * front[:, None]) * (1 + 0.5 * front)


def posterior(items, cov=K, vertical=0.72, shared=0.1):
    H, R, cost = geometry(items, cov, vertical, shared)
    cross = H @ cov @ contrast
    gain = solve(H @ cov @ H.T + R, cross, assume_a="pos") if cost else np.empty(0)
    return gain, contrast @ cov @ contrast - cross @ gain, cost


def choose(method):
    picked = []
    cost = 0
    while cost < budget:
        usable = [
            z
            for z in candidates
            if z not in picked
            and z[0] not in {a[0] for a in picked}
            and candidate(z)[2] <= budget - cost
        ]
        if not usable:
            break
        if method == "uniform":
            order = [0, 11, 5, 8, 2, 3, 6, 9, 1, 4, 7, 10]
            key = lambda z: 30 - order.index(z[0]) - 0.01 * candidate(z)[2]
        elif method == "front":
            key = lambda z: front[z[0]] / (candidate(z)[2] ** 0.4)
        elif method == "state":
            key = lambda z: (shallow[z[0]] + 0.4 * front[z[0]]) / (
                candidate(z)[2] ** 0.4
            )
        elif method == "uncertainty":
            before = posterior(picked)[1]
            key = lambda z: (before - posterior(picked + [z])[1]) / candidate(z)[2]
        elif method == "robust":
            alt = [(K, 0.72, 0.10), (np.exp(-space / 220 - time / 6), 0.50, 0.28)]
            before = [posterior(picked, *c)[1] for c in alt]
            key = (
                lambda z: min(
                    (v - posterior(picked + [z], *c)[1]) / v
                    for c, v in zip(alt, before)
                )
                / candidate(z)[2]
            )
        else:
            key = lambda z: lottery[z]
        z = max(usable, key=key)
        picked.append(z)
        cost += candidate(z)[2]
    assert cost == budget
    return picked


output = []
design = []
for trial in range(30):
    lottery = {z: rng.random() for z in candidates}
    for name in ["random"] + (
        ["uniform", "front", "state", "uncertainty", "robust"] if trial == 0 else []
    ):
        sites = choose(name)
        infer, se2, cost = posterior(sites)
        H, R, _ = geometry(sites, K, 0.72, 0.1)
        for i, d, f in sites:
            design.append(
                dict(
                    method=name,
                    trial=trial,
                    km=x[i],
                    depth=d,
                    visit_spacing=f,
                    cost=candidate((i, d, f))[2],
                )
            )
        for law, Ktrue, vertical, noise in [
            ("design", K, 0.72, 0.10),
            ("persistent_biased", np.exp(-space / 220 - time / 6), 0.50, 0.28),
        ]:
            Htrue, Rtrue, _ = geometry(sites, Ktrue, vertical, noise)
            # Common random truth draws per law and trial, independent of selected positions.
            rg = np.random.default_rng(
                94001 + trial + (1000 if law == "persistent_biased" else 0)
            )
            true = rg.multivariate_normal(np.zeros(N), Ktrue, 1200)
            eps = rg.multivariate_normal(np.zeros(len(H)), Rtrue, len(true))
            values = true @ Htrue.T + eps + (0.18 if law == "persistent_biased" else 0)
            score = 0.10 - true @ contrast
            fitted = 0.10 - values @ infer
            se = np.sqrt(se2)
            radius = 1.96 * se
            correct = np.sign(fitted) == np.sign(score)
            decisive = abs(fitted) > radius
            output.append(
                dict(
                    method=name,
                    trial=trial,
                    law=law,
                    cost=cost,
                    sites=len(sites),
                    width=2 * radius,
                    info_nats=0.5 * np.log((contrast @ K @ contrast) / se2),
                    paths=len(true),
                    rmse=np.sqrt(np.mean((score - fitted) ** 2)),
                    coverage=np.mean(abs(score - fitted) <= radius),
                    correct=np.mean(decisive & correct),
                    wrong=np.mean(decisive & ~correct),
                    abstain=np.mean(~decisive),
                )
            )
save(output, "network")
save(design, "network_layout")
