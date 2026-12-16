from base import *
from prospective import key

v = np.load(C / "cube.npz")["v"]
settings = dict(
    title="Prospective RSS verification of 30-day SST predictions",
    status="frozen design only, no field observations or external registry receipt",
    worktree="99aaaec4fee5c34b41f60ef784875830dbf44a1a",
    lat=key(lat),
    lon=key(lon),
    training=key(v[:3652]),
    training_dates="2010-01-01 through 2019-12-31",
    model_order=["ExtraTrees", "EOF-AR"],
    parameters="paper/submission/results/spatial_parameters.json in pinned worktree. 46-day direct modal increments, 200 trees, leaf 5, feature fraction 0.5, no bootstrap, seed 20261010, lags 0/1/6/13. Frozen EOF-AR propagated 46 steps. No updates.",
    inputs="NOAA OISST v2.1 final through issue day minus 16, archived release evidence and observed retrieval before issue required",
    start="first UTC issue date in or after 2027 with public hash, verified receipt, immutable predictions and complete inputs before target",
    window="18:00 inclusive to 18:15 exclusive UTC on issue date. Target calendar day = issue + 30 days.",
    days=1095,
    stop="1095 consecutive calendar issue days including first, no extensions, optional stopping or interim tests. Report all gaps. Under 900 paired targets descriptive only.",
    target="Yellow–Bohai fixed 651 centres. First available RSS AMSR2 v8.2 daily pass 2 within 90 days after each target, 0<=hour<24 UTC, -3<=SST<=35 Celsius, land/coast/sea_ice/noobs all zero, at least 20 cells. No version substitution. Lock at last target + 90 days.",
    estimand="equal day mean of cosine-area normalised MSE(EOF) minus MSE(Tree) on jointly observed scored cells, Celsius squared",
    minimum_effect=0.1,
    test="one family of one, two-sided centered circular calendar block 60, 9999 replicates seed 7621, plus-one p against zero, alpha .05, percentile 95% CI. Preserve missing days. Report practical support only if CI clears +/-0.10 and p<.05. Seasonal and source comparisons exploratory.",
    budget="No independent calibration. Product only. No latent winner. Sensitivity ratios 0.45 0.5 0.501 0.51 0.55 0.60 0.75 1 times gap.",
    design="fixed feasibility cohort, underpowered for 0.1. Never infer equivalence from non-rejection.",
    archive="Externally timestamp each receipt and forecast digest before target, verify prior to scoring. Log every missed issue, never backfill. Quarantine revisions or missing timestamp evidence.",
)
p = D / "PROSPECTIVE_PROTOCOL.json"
with p.open("x") as file:
    json.dump(settings, file, indent=2)
with (D / "PROSPECTIVE_PROTOCOL.sha256").open("x") as file:
    file.write(digest(p) + "  " + p.name + "\n")
