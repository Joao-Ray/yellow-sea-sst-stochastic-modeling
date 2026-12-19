# Phase 20 | What the Yellow Sea records can test

**Outcome.** The archive can challenge a shared temperature–salinity retention model at stated tolerances. It supplies no independent covariance calibration for the priced observations. The external test and hardware pilot have no outcomes here.

## Evidence and source boundary

The inherited basis is [Phase 19 at 4d8a433](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/tree/4d8a433cfc44d071a43468c6ff13918d8ab23f30/reproducibility/phase_19), particularly its executive summary, model register, calibration inventory and ocean physics files. This review used the exported [cast contrasts](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/4d8a433cfc44d071a43468c6ff13918d8ab23f30/reproducibility/phase_19/ocean_physics/casts.csv). I did not independently reprocess raw hydrography. The inherited environment date is not evidence of real-time data availability.

The [Argo programme](https://doi.org/10.17882/42182) and participating national programmes make these data available through the Global Ocean Observing System. One KMA float, WMO 6990659, supplied 94 profiles in June–December 2024. These include a previously examined platform. Temperature and practical salinity contrasts subtract the mean over 20–D dbar from the mean over 8–20 dbar. Forty-five profiles support D = 40 dbar. The 41 usable adjacent file pairs share casts and have a median displacement of 8.52 km. File adjacency cannot establish a fixed water parcel or uniform sampling interval. No conversion from these pressure bins to an independently verified mixed-layer depth is justified.

## A diagnostic separating individual tracer failure from incompatibility

For each tracer with early contrast x and late contrast y, intersect [0,1] with the set of retentions r satisfying |y − rx| ≤ d. For x = 0 the set is all or empty according to |y| ≤ d. Otherwise sort the two interval endpoints before intersection. The unit scale sets d to 1 °C for temperature and 0.10 for practical salinity. Scale two doubles both. These inherited choices describe total discrepancy scenarios. They have no certified coverage.

| Lower edge D (dbar) | Scale | Usable pairs | T alone fails | S alone fails | Both fail separately | Both feasible separately, no common r | Common r feasible |
|---|---:|---:|---:|---:|---:|---:|---:|
|40|1|41|9|2|5|3|22|
|40|2|41|2|3|2|0|34|
|50|1|32|6|1|5|2|18|
|50|2|32|1|2|3|0|26|
|60|1|25|6|0|4|2|13|
|60|2|25|1|1|2|0|21|

Only three of the nineteen failures at D = 40 and scale one arise solely from requiring a shared retention. In sixteen, at least one tracer fails even with its own retention. At scale two all seven failures involve an individually impossible tracer. Allowing distinct exchange rates cannot cure those discrepancies within the assumed model. The table diagnoses constraints, not causal processes. Pressure ranges share measurements and changing D changes eligibility. Counts are descriptive. No independent-binomial intervals apply.

Reproduce from the pinned Phase 19 ocean_physics directory with Python 3. T and S are exclusive categories. TS means both individual fits failed.

```python
import csv
from collections import Counter
for D in (40,50,60):
    rows=list(csv.DictReader(open('casts.csv')))
    for scale in (1,2):
        counts=Counter()
        for a,b in zip(rows,rows[1:]):
            lo,hi=0.,1.
            bad=[]
            for name,limit in [('T',scale),('S',.10*scale)]:
                key=name+str(D)
                if not a[key] or not b[key]:break
                x,y=float(a[key]),float(b[key])
                if x==0:
                    l,h=(0,1) if abs(y)<=limit else (1,0)
                else:l,h=sorted(((y-limit)/x,(y+limit)/x))
                lo,hi=max(lo,l),min(hi,h)
                if max(0,l)>min(1,h):bad.append(name)
            else:counts[''.join(bad) or ('conflict' if lo>hi else 'pass')]+=1
        print(D,scale,counts)
```

## From a discrepancy allowance to an auditable joint budget

For tracer j write the observed contrast as true contrast plus measurement and mapping error m. Under a proposed retention r, the observed late minus r times early contrast equals the physical departure F plus m_late − r m_early. Include the following items, retaining common inputs once.

| Term | Measurement needed | Failure if missing |
|---|---|---|
| Thermometer, conductivity and pressure response | Serial-linked standards, as-found drift, co-located reference profiles, response lag and pressure sensitivity | QC and instrument resolution cannot certify a contrast bound |
| Moving interface and bin geometry | Repeated salinity and temperature density profiles, surveyed depth, layer volumes, interpolation uncertainty and entrainment | Interface heave can mimic exchange |
| Lateral replacement and tides | Simultaneous cross-front gradients, current profiles, float trajectories, tidal phase and independent turbulent flux or microstructure | A snapshot of speed does not measure irreversible mixing |
| Surface, bottom and freshwater forcing | Synchronized heat and freshwater fluxes, radiation penetration, river input, bottom heat flux and vertical redistribution | Temperature and salinity departures need separate forcing terms |
| Space and timing | Raw clocks, horizontal displacement, coincident gradients, representativeness at native support | Nearby coordinates need not describe the same parcel |

With a joint deterministic set K for all errors, project K through these signed loadings. For independent box choices of bounds the sufficient scalar allowance is F_max + m_late,max + r m_early,max. This outer bound may discard cancellation. With a covariance description for the stacked errors use the full transformed covariance A K Aᵀ, where A contains both tracer rows and all time weights. Shared terms may cancel or reinforce. Covariance alone does not furnish a pathwise bound. A probabilistic region needs a joint law or simultaneous coverage construction spanning the inspected pairs, candidate rates and stopping rule. Reserve part of the total error budget for uncertainty in a fitted region. A pointwise standard error cannot be treated as a hard discrepancy limit.

For a fixed two-layer model with positive thicknesses h1 and h2 and exchange velocity k, r = exp[−∫ k(1/h1 + 1/h2) dt]. A nonempty admissible set bounded away from zero limits the integrated rate. An empty set rejects the budget or model. An admissible set approaching zero permits arbitrarily large integrated exchange. Conversion to velocity additionally requires bounds on layer thicknesses and duration, and a pointwise velocity ceiling needs further regularity. The available evidence supplies no independent finite ceiling on actual exchange. The archived proxy tolerances cannot fill that gap.

## Why the channel law is a separate experiment

Ordinary readings O, calibration readings C and joint purchases J need a simultaneous residual record, including the signed difference D of the two J components. D here denotes an instrument contrast, distinct from the pressure endpoint above. Preserve acquisition order and real elapsed time. Condition on the modeled shared intercept before attributing remaining persistence to residuals. For a unit-normalized difference (J1 − J2)/√2 its variance is (Var J1 + Var J2 − 2 Cov(J1,J2))/2. Cross-time covariance uses all four paired terms. Include cross-covariances with O and C as well. The full residual matrix must be positive semidefinite. Individual channel variances cannot certify the resulting decision risk.

The Phase 19 switch requires fresh O and C residuals with the prescribed structure and a valid first joint difference. Empirical checks of each marginal cannot establish those conditions. Even independent streams can each contain persistent offsets. For unit-variance equicorrelated readings the mean variance is ρ + (1−ρ)/n. At hypothetical ρ = 0.10 it cannot fall below 0.10. This illustrates a loss of information, with the actual power bound requiring the full model calculation. Neither this value nor 0.005 has been measured here. The brief dual CTD segment and unrelated OOI calibration assets cannot identify a joint law. The proposed bench comparison is a feasibility stage. A deployment test must separately quantify map error and common upstream uncertainty.

## Independent evidence and exclusions

* [Argo data guidance](https://argo.ucsd.edu/data/data-faq/) explains delayed salinity corrections and adjusted-error fields. Audit these at each accepted level with thermal-lag and pressure contributions. No profile error series in the cast summary certifies full joint uncertainty.
* [Copernicus GLORYS12](https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description) assimilates in situ profiles and surface observations. Specific ingestion of this float remains unresolved. Require record-level ingestion or documented withholding. Do not multiply evidential weight by counting the float again via reanalysis. Monthly mean flow times monthly gradient omits covariance and cannot close a tidal heat budget.
* [KIOST S-ORSCTD_TS v1.1](https://sciwatch.kiost.ac.kr/handle/2020.kiost/46423) describes fixed-line ten-minute T/S/depth measurements in 2015–2023 at 37.4231° N, 124.7381° E. This could challenge a moving-float interpretation in a new historical study. Only catalogue metadata were checked. It is outside the locked Yellow Sea rectangle and year. No verified coincident currents, fluxes, instrument swaps, independent calibration chain or assimilation exclusion entered this review.
* [Yellow Sea microstructure observations](https://www.sciencedirect.com/science/article/pii/S0924796308003047) motivate resolving internal waves and tidal phase. They cannot supply a contemporaneous dissipation bound at the float. [JCGM 100:2008, §§5.2 and 7](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6) provides the background for retaining correlated inputs and reporting covariance.

No new instrument observations were obtained. The four-region external protocol remains untouched. No physical preference for a purchase, validated field error rate, causal explanation of mixing or cross-basin transfer follows.

