# Reviewer 3

Simulated assessment of the Phase 7 manuscript and supporting packet at `0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6`. Paths below are relative to `reproducibility/phase_07_robust_identifiability/`.

## Overall assessment

The clearest empirical finding is that two satellite temperature products on a held-out Yellow–Bohai sample disagree by more than the sum of their calibration allowances. The paper derives a second result for situations in which usable bias and variance limits are already available. It quantifies how far a score must move from a tie before a rule can safely declare a forecast winner. Both results deserve prominence. The present sequence makes the reader work out which quantities can be connected, which results apply to the actual ocean sample and what would make the decision rule usable in practice. The supporting material establishes a retrospective incompatibility diagnostic, conditional mathematical results and a synthetic comparison of decision procedures. Latent forecast ordering, the cause of the incompatibility and prospective performance remain unestablished.

## Who would be interested in the results, and why

Ocean forecasters and developers of satellite products face a concrete evaluation problem when a change in sensor or sampling coverage changes the apparent performance of their models. Researchers who verify weather or environmental forecasts with imperfect reference measurements face the same distinction between ruling out a calibration model and establishing an ordering. Observing-system designers and applied statisticians may value the explicit cost of abstaining under moment bounds. The broad point will travel if the manuscript shows exactly how an investigator would decide whether a proposed evaluation can support a ranking.

## Major strengths

- The observed gap has a simple interpretation. On the common support and under the joint budget, no one temperature field lies within both allowances. The proof states the shared metric requirement, and the manuscript flags overlap among the one-axis checks. `MANUSCRIPT.md` lines 7–11 and `JOINT_DISTRIBUTION_SHIFT_THEORY.tex` lines 55–64.
- The directional result declares its assumptions, treats a declaration at a true tie as an error and states the optimality class. The supplied numerical suite passed when rerun, covering 25 coupling LP pairs, 16 moment witnesses and the missing-cell vertices. `ROBUST_IDENTIFIABILITY_THEORY.tex` lines 17–29 and 31–82 and `scripts/check_theory.py`.
- The authors disclose results that would be easy to downplay. The primary regional intervals all contain zero, the seasonal adjustment reverses the sign of the physical association, the synthetic rule loses coverage after informative zero-filled missingness, and the cold replay fails its joint criterion. `MANUSCRIPT.md` lines 21–45 and `configs/PROTOCOL.json` lines 22–49.

## Major Concerns

### R3-M1

- **Severity** Major
- **Blocking** Yes
- **Axis** Scientific importance and readability for nonspecialists
- **Claim pointer** The abstract, Figure A and discussion use an observed calibration failure and a conditional decision frontier to answer when changing ocean observations can support a ranking.
- **Evidence pointer** `MANUSCRIPT.md` lines 3–19 and 47–51, Figure A panels a and b, `CAPTIONS.md` line 5, `ROBUST_IDENTIFIABILITY_THEORY.tex` lines 17–29, and the `original` row of `../phase_06_scientific_breakthrough/results/anchor_holdouts.csv`.
- **Concern** Figure A places the observed excess of about 0.665 °C beside a boundary indexed by a forecast-loss bias cap in °C². The caption distinguishes their units and meaning. The main text still lacks a worked path through the two diagnostics for a single empirical target. The held-out RMS excess rules out the joint allowances for that evaluation support. The decision frontier requires a valid cap on the mean bias and a variance bound for the aggregate loss contrast, including dependence. The archive leaves those prerequisites unmet for an actual shelf ranking. The discussion describes both failures clearly, but a reader reaches it only after several physical, synthetic and retrospective results that answer distinct questions.
- **Why it matters** A reader cannot readily tell what rejecting the allowances permits them to conclude about forecast skill or under what conditions the second diagnostic could be used. The manuscript currently leaves the main interdisciplinary inference implicit and invites interpreting the empirical excess as an input to the power guarantee.
- **Resolution test** State near the beginning what temperature, support and loss comparison define a ranking. Use the actual holdout as a worked example, including its 167 dates and four held platforms, and show where the inference stops. For the next step, show what evidence would certify the loss-contrast bounds or use an explicitly hypothetical illustration. If the manuscript claims an empirical winner, demonstrate the prerequisites on matched, independently auditable observations for that target.

### R3-M2

- **Severity** Major
- **Blocking** Yes
- **Axis** Technical soundness and scientific importance
- **Claim pointer** The abstract and main synthetic result attribute better coverage and fewer correct declarations at equal cost to a robust observing design compared with nominal directional observations.
- **Evidence pointer** `MANUSCRIPT.md` lines 5 and 29–37, Figure D, `results/network_layouts.csv` lines 51–62, `results/network_operating.csv` lines 92–103, and `scripts/network.py` lines 135–178.
- **Concern** At the primary six-unit cost both methods choose surface sensors at exactly the same sites, 0, 1, 3, 4, 5 and 6. The comparison changes the estimator gain and the interval cutoff. Recomputing both procedures on these locations and the same correlated-shift draws recovers the reported 81.95% and 100.00% coverage and 82.40% and 47.23% correct declarations. The corresponding widths are 0.286 and 0.933 °C².
- **Why it matters** The headline comparison supports a trade-off between two ways of using the same observations. Site selection contributes no difference at the primary budget. The paper's interpretation matters to readers deciding whether to move sensors or change how existing measurements inform a decision.
- **Resolution test** Identify the coincident layouts in the abstract, results and Figure D legend, and attribute the six-unit contrast to gains and cutoffs. Any separate claim about the contribution of placement requires a comparison holding the decision and coverage rule fixed across layouts.

### R3-M3

- **Severity** Major
- **Blocking** No
- **Axis** Technical soundness and readership interest
- **Claim pointer** The cold-event replay uses paired evidence from 2025 and partial 2026 to assess whether widening an interval yields a useful coverage gain.
- **Evidence pointer** `MANUSCRIPT.md` line 45, `EXTREME_EVENT_VALIDATION.md` lines 3–15, `results/extreme_paired_replay.csv` rows `2025,cold,block14max` and `2026,cold,block14max`, `configs/PROTOCOL.json` lines 36–42, and `scripts/statistical_validation.py` lines 85–119.
- **Concern** The selected 2025 gain was measured over 3,991 cold cell-days on 229 contributing dates, while the partial 2026 window contained 1,016 cold cell-days on 128 contributing dates and ran through August 31. Coverage weights cell-days, while the paired area-weighted score gives each contributing date equal weight. The positive 2025 coverage interval accompanies a substantially wider band and a score interval extending above zero. In partial 2026 the coverage interval spans zero and the score interval is above zero. The text gives the first year's 95% intervals but describes the second only qualitatively and leaves the three-part acceptance rule to supporting files.
- **Why it matters** Readers could treat a positive 2025 interval as evidence of useful detection or compare the years as two replications with a common seasonal window. These archive replays assess previously viewed data and show a coverage and width trade-off under two different windows.
- **Resolution test** Present the calendar windows, event counts and both paired interval estimates next to the joint gate. State that the gate requires coverage of at least 90%, a positive lower bound on coverage change and a nonpositive upper bound on score change. Treat operational confirmation as a separate frozen evaluation.

### R3-M4

- **Severity** Major
- **Blocking** No
- **Axis** Technical soundness and reproducible delivery
- **Claim pointer** Data availability directs the reader to a linked release, and the discussion reports a timestamped prospective rehearsal.
- **Evidence pointer** `MANUSCRIPT.md` lines 51–55, the link annotations on manuscript PDF page 7, `README.md` lines 7–21, `scripts/figures.py` lines 15–21 and 31–47, `scripts/statistical_validation.py` lines 11–13 and 85–88, `scripts/prospective_rehearsal.py` lines 89–109 and 112–158, `source_data/rehearsal/STAGE_MANIFEST.json`, and `PROSPECTIVE_READINESS.md` lines 3–13.
- **Concern** The manuscript PDF links the six references but supplies no link to the exact release cited in its data statement. Two of the documented entry points read sibling-phase assets, including Phase 6 holdout and extremes tables and the Phase 6A plotting code. Those inputs exist in the repository, but a reader extracting only Phase 7 cannot follow the run sequence. There is also a specific machine-readability fault in the prospective artifact. Both shipped timestamp tokens verified against their respective bytes with OpenSSL, but a strict JSON parser rejected `STAGE_MANIFEST.json` at line 90 column 2. After the closing brace the file contains the literal characters `\n`, as generated at line 107 of the script. Verification on the original bytes establishes existence of the signed manifest at the certified time. The manifest carries hashes of arrays generated in memory, and the rehearsal lacks a contemporaneous record of NOAA first availability or forecast issuance.
- **Why it matters** A reader needs the immutable checkout and inherited inputs to reproduce Figure A and the archival contrast. An automated staging verifier needs a manifest it can parse as well as a receipt it can authenticate. Altering the signed bytes would break the existing binding.
- **Resolution test** Link the exact checkout or deposition from the paper and inventory the sibling inputs with reproduction commands. Preserve the signed bytes and document the legacy parse procedure. Use a valid JSON writer for a new artifact and bind a separate receipt to its own bytes if timestamping it. State in the main text that the rehearsal verified staging and that the prospective cohort remains inactive.

## Minor Comments

### R3-m1

- **Severity** Minor
- **Axis** Readability for nonspecialists
- **Affected element** Regional comparison labels and sign
- **Evidence pointer** Figure E, `CAPTIONS.md` line 21 and `scripts/regions.py` lines 46–55 and 85–103.
- **Issue** The plots distinguish direct, scaled and local fits, but the display does not say what was scaled or where the local model learned.
- **Required correction** Define scaling using each grid cell's 2019–2021 temperature mean and standard deviation, and specify that the local fit uses destination-region training temperatures. Keep the direction of the score contrast in its caption.

### R3-m2

- **Severity** Minor
- **Axis** Readability for nonspecialists
- **Affected element** Figure D terminology
- **Evidence pointer** Figure D and `CAPTIONS.md` line 17, `scripts/network.py` lines 125–131 and 153–159.
- **Issue** The caption leaves MNAR unexplained and the panel c quantity requires interpretation beyond the axis label.
- **Required correction** Spell out missingness driven by unobserved temperatures and describe panel c as the half-log ratio of nominal contrast variance before and after measurement.

## Technical failings that need to be addressed before the case is established

R3-M2 requires correction of the claimed design contribution. R3-M1 requires an explicit chain from observational compatibility to an empirical decision certificate, or a manuscript centered on the scoped diagnostic and conditional result. R3-M3 and R3-M4 affect interpretation and reuse of the accompanying checks.

## Assessment against Nature-style criteria

- **Originality** The strongest candidate is the exact combination of worst-case false declarations and correct-declaration limits for the specified symmetric threshold rule, applied to comparing forecasts under observation shift. The paper appropriately credits classical moment methods and Fréchet bounds. It gives readers too little direct comparison with the cited biased-proxy and robust-validation work to judge the size of the conceptual advance.
- **Scientific importance** A necessary compatibility check can prevent a wrong conclusion about forecast skill. The current empirical case demonstrates that this failure can occur on one held support and leaves its prevalence and a successful real-ocean certification unassessed.
- **Interdisciplinary readership** A reader who evaluates models against data from changing instruments has a reason to care. The lesson would be clearer if the first figure and accompanying narrative led from failed compatibility to the specific next evidence needed for a decision.
- **Technical soundness** The triangle-inequality argument and the sharp moment statements have explicit assumptions and supplied proofs. The main design interpretation needs correction, and the packet provides no empirical calibration of the moment bounds or prospective evidence of operation.
- **Readability for nonspecialists** The opening question and the visible incompatibility in Figure A are accessible. The text needs earlier definitions for RMS, target forecast loss and score bias, and clearer signposting of where the measured, simulated and conditional evidence applies.

## Recommendation posture

Major revision. The conditional statistical result and the observed incompatibility warrant continued consideration. A broad-interest case would require a clearer account of how readers can use the two results together, a design claim that matches the synthetic comparison, and a release that supports direct verification.
