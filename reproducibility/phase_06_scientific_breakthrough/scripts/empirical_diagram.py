"""Re-use audited group-specific matched and transfer contrasts as a boundary stress test."""

from common import *
from src.statistics.partial_identification import lens, outer_interval
from identification import conditional_contrast
from src.statistics.bootstrap_inference import draws

prior = PHASE.parent
z = pd.read_csv(prior / "phase_03_empirical/PARTIAL_IDENTIFICATION_RESULTS.csv")
y = z.query("era=='dev' and h==30 and pair=='TreeEOF' and ratio==.55")
out = []
for r in y.itertuples():
    out.append(
        dict(
            region="Yellow–Bohai",
            group=r.group,
            n=r.n,
            D0=r.D_O,
            D1=r.D_A,
            G=r.G,
            R=r.R,
            r_min=r.r_min,
            r_tie=r.r_tie,
            r_tie_ratio=r.r_tie / r.R,
            assumed=0.55 * r.R,
            sample_lo=r.lens_lo,
            sample_hi=r.lens_hi,
            outer_lo=r.outer_lo,
            outer_hi=r.outer_hi,
            conclusion="hypothetical deviation, observed-support only",
        )
    )
r = pd.read_csv(RESULTS / "cross_region.csv").query("age==0 and support=='paired'")
# Propagate moments together on the common support. Use exact per-date squared distances from frozen fits.
# Cross-region results provide only pooled R and G, so their bound here remains a sample sensitivity.
for a in r.itertuples():
    out.append(
        dict(
            region=a.region,
            group=a.mode,
            n=a.days,
            D0=a.D,
            D1=a.D_alt,
            G=a.G,
            R=a.R,
            r_min=a.r_min,
            r_tie=a.r_tie,
            r_tie_ratio=a.r_tie / a.R,
            assumed=0.55 * a.R,
            sample_lo=a.bound_lo,
            sample_hi=a.bound_hi,
            conclusion="sample sensitivity only",
        )
    )
save(out, "empirical_diagram")
season = y[y.group.isin(["DJF", "JJA", "MAM", "SON"])]
mass = season.n / season.n.sum()


def synthetic_ratio(k):
    return conditional_contrast(season.D_O, season.G, k * season.R, mass)


for k in [0.5, 0.55, 0.75, 1]:
    print("Season product-reference intervals", k, synthetic_ratio(k))
