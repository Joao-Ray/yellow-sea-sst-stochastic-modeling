# Phase 6 round 3: power at a shared nominal false-declaration target

## New simulation and result

The [released Phase 6 inference experiment](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/f0816e4539be1eae88c6238bd9d94d1cbc862bf3/reproducibility/phase_06_scientific_breakthrough/scripts/inference.py) compared procedures with materially different operating risks. To compare them more fairly, we froze one nominal 5% false-direction target, calibrated each of three scores on 6,000 independent complete-support Gaussian null paths, and evaluated on 10,000 fresh paths per scenario. The three scores use the same path mean: a fixed-width unstudentized score, a 59-lag Bartlett HAC score and a 146-lag fixed-bandwidth score. Thresholds are held fixed in all stress evaluations.

| Test scenario | Wrong-direction decisions under zero contrast: constant / HAC / fixed-b | Correct at true +0.30 °C²: constant / HAC / fixed-b |
| --- | --- | --- |
| Matched generator | 4.66% / 4.90% / 5.20% | 17.61% / 16.05% / 15.05% |
| Observation persistence raised from 0.97 to 0.99 | 17.02% / 14.95% / 11.61% | 25.97% / 22.93% / 17.71% |
| Undeclared common mean shift +0.15 °C² | 8.01% / 7.58% / 7.74% | Not evidence of improved power; the shift favors positive declarations. |

Under the matched generator, HAC and fixed-b had 1.56 and 2.56 percentage points fewer correct decisions than the calibrated constant-width comparator at +0.30 °C², with paired 95% Monte Carlo intervals of [−2.12, −1.00] and [−3.20, −1.92] points. The held risks are estimates rather than equal realized risks; individual Wilson intervals for the matched null all include 5%, and this individual experiment does not establish a uniform size or power guarantee. More persistence made every procedure exceed the target; a common mean shift did likewise. The correct rate can rise as false declarations rise, so neither shifted setting demonstrates power at controlled risk.

## Scope and reproducibility

This is a new, narrow, complete-support simulation, not a replication of the eight-method release and not ocean validation. It analytically averages the source design's six equally weighted spatial locations with exponential range 180 km and proxy error correlation 0.75. The daily trajectory combines a 30-day Gaussian moving average and a stationary Gaussian observational AR(1) averaged across two products. Use of the matching law for calibration is a simulation convenience, not an available real-ocean oracle. Negative and positive alternatives share random paths within scenario. Binomial Wilson intervals describe test-path uncertainty conditional on frozen thresholds; paired power intervals use the Monte Carlo variance of paired indicator differences. No confidence interval here includes model or calibration-law uncertainty.

Run `node simulate_risk_power_r3.mjs .` with Node.js. The program checks the fast rolling-window Bartlett calculation against its direct lag sum, then writes [all outcomes](R3_RISK_POWER.csv) and [paired power contrasts](R3_PAIRED_POWER.csv). Each reported method was applied to the same test paths. No files outside this directory or additional packages are needed.

## Manuscript disposition

Add the following to the decision-risk section, with the longer table in Extended Data:

> In a complete-support Gaussian experiment, separate null calibration put three procedures near the same nominal 5% directional error target. The two studentized scores did not improve correct decisions over a calibrated constant-width benchmark at a true difference of +0.30 °C². A prespecified increase in persistence or a common observation shift moved every procedure above the nominal false-declaration target. These failures limit the transfer of simulation-calibrated rankings; they do not establish which reference law applies in the ocean.

**Editorial decision remains unchanged:** evidence for diagnostic abstention and sensitivity is stronger than evidence for better ranking. Do not raise the prior screening score on the basis of this negative synthetic result. The next acceptance-critical test is independent documented reference data and a frozen external evaluation. Other figure edits remain possible with existing results.
