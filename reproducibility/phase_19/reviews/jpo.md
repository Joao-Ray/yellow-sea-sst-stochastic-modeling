# Internal simulated JPO review

Scope at review time included validation/README.md and design.py, calibration/README.md and theory/information_saturation.tex. This reviewer worked on the separate heat and salt analysis and did not author these reviewed files. No external peer review or independence from the broader research effort is implied.

## Overall assessment

For physical oceanographers the useful insight is that excitation at multiple gains may separate an instrument offset from a response, while an upstream error may still follow the signal. This is a falsifiable design proposal. No controlled change in Yellow Sea exchange or oceanic error ceiling is demonstrated. A physical attribution paper would require major new observations. A methods paper can retain this experiment as conditional planning.

## Major concerns

**JPO-M1. Blocking for an ocean attribution.** In validation/README.md the powered experiment uses gains 1/2 and 1. In a closed fixed-depth two-layer problem an initial upper perturbation has lower gain at most the upper volume fraction. Unit gain is impossible for positive lower thickness. Define these values as normalized planning levels and propagate the independently estimated scale and its uncertainty. Site-specific changes in motion and forcing may alter both gain and covariance. The Cartesian covariance class in theory/information_saturation.tex may then be only an outer relaxation. Freeze how a joint model is checked before interpreting any observed crossing.

**JPO-M2. Blocking for a claim of field error control.** ABBA in validation/README.md cancels a constant and linear trend for exact spacing. For a sinusoidal site mismatch at period P hours the worst retained amplitude fraction in four equally spaced point samples is |1−z−z²+z³|/4 with z = exp(2πi 24/P). At an illustrative 12.4206 h this is 0.08717. The same calculation needs actual averaging windows, recording times and swap delays. Include measured tidal phase, spring and neap replication, and hold out a site. The stipulated reference errors must include temperature-dependent response lag and unresolved vertical motion. The planning calculation can remain a conditional Gaussian exercise.

**JPO-M3. Blocking for empirical identification of persistence.** In theory/information_saturation.tex a repeated calibration action breaks an obstruction only if it measures the relevant latent direction with unbounded cumulative precision. A local thermometer standard is blind to a common upstream initial anomaly. The dual-channel CNV samples in calibration/README.md cannot detect this component by subtraction. Require independent forcing data or intervention and preserve inconclusive classifications where the intervention does not distinguish the mechanisms.

## Minor comments

**JPO-m1.** In validation/design.py the noise subtraction presumes known block variance. Report empirically uncertain covariance as a separate sensitivity calculation before procurement. Do not translate 77 hypothetical blocks into a field minimum.
