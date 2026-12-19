# Internal simulated review of ocean metrology

Scope limited to theory/robust_sequential_identification.tex, the baseline model in theory/phase18_independent_audit.tex, theory/physical_observation_design.tex and ocean_physics/README.md. The reviewer contributed to separate calibration and validation materials. This cross-review concerns other contributors' models and is not external peer review.

The one-joint policy is of interest to sequential decision researchers and designers of reference systems. Its most striking implication for practitioners is where robustness disappears. The distinction between a tracer mismatch screen and an error bound is sound. I recommend conditional mathematical presentation only.

## Major concerns

**MTR-1. Blocking for operational use.** The switch policy's fresh calibration assumption carries real risk. In the baseline tie at θ=.1, b=.2, e=−.1 replace calibration noise i by √r Z + √(1−r) Z_i with independent standard normals independent of every other stream. Keep all single-reading marginals unchanged. Continue the plus score hypothetically for all 65 fallback pairs. By the displayed update it is normal with mean −.4y−.25−.16×65 and variance v+.16(130+65×64r). Terminal score ≥3.06 guarantees some declaration, including paths stopped earlier by either sign. Both are errors. At r=.1 the normal upper tail is about .06530, already above .05. At r=1 it is about .29336. This challenges any robustness claim extending to reference reuse, without contradicting the stated theorem. Put the restriction in the abstract and report this sensitivity. Independent reset evidence and bounds on common reference errors are required.

**MTR-2. Blocking for a measured exchange ceiling.** The endpoint box in the physical supplement is a deterministic relaxation. Adjusted hydrographic QC flags and a 0.10 salinity scale do not imply a simultaneous bound on calibration drift, salinity conversion, transport or interpolation. A depth-independent additive constant cancels from upper minus lower means. An error proportional to pressure does not, even with perfect time stability. For a term c times pressure, equal pressure weighting gives c(14−30) at D=40, yielding an endpoint discrepancy −16c(1−r) at retention r. Preserve the unrestricted range and obtain a slope calibration across pressure before using the uncertainty box quantitatively.

## Minor comments

**MTR-3.** Define the purchased joint difference explicitly as first channel minus second with noise variance two. Keep pressure in dbar distinct from geometric thickness. The physical readme already distinguishes these coordinates. Group field assumptions beside the numerical certificate to aid nonspecialist readers.
