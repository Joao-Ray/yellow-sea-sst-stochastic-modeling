# Joint calibration dependence can make sequential ocean forecast decisions unattainable

## Abstract

Repeated ordinary readings, calibration readings and synchronous differences may share persistent error. We extend a prospective standardized ocean forecast comparison to a joint covariance class with no assumption of residual independence. An explicit positive definite Gaussian factor construction yields an upper bound on correct decisions even for an oracle revealing all the information in an infinite observation tape. At persistent residual fraction 0.05, power at a specified separated alternative cannot exceed 94.224% under 5% false-call risk at a tie. Its cutoff is approximately 0.04779, sharpened to 0.04590 by a shared-tie two-alternative certificate; the corresponding independent-factor one-sign obstruction occurs above 0.08698. At 0.05 the shared-tie power ceiling for at least one alternative is 93.389%. Below these thresholds feasibility is unresolved in general. A finite-family contrast rule controls unconditional false calls under arbitrary stopping, with power requiring additional access and margin conditions. A retrospective analysis of 41 adjacent Yellow Sea float cast pairs separates three failures of a common heat–salt retention constraint from sixteen failures of at least one individual tracer at illustrative tolerances. No new instruments have been measured. Two independently traceable reference systems and a five-reset feasibility protocol are proposed to test, rather than assume, the covariance model.

# The decision and its measurements

A monitoring system may declare either of two competing forecasts better, or abstain. Phase 19 quantified how one sequential policy could fail under weak correlation in its joint channel, and derived a switch guarantee conditional on fresh ordinary and calibration readings. The remaining dependence question concerns the complete action menu, including the information in the synchronous pair sum. A separate question is whether an actual reference system supplies the independent information a model assumes.

Keep the standardized advantage $\theta$, unknown common shift $b\in[0,.2]$, and calibration response discrepancy $|e|\le b/2$. Sign $s$ is wrong when $s\theta\le.1$; require a global probability of any wrong call at most $.05$ and a probability of the correct sign at least $.95$ when $|\theta|\ge1.1$. Let $U\sim N(0,1/4)$ be a persistent intercept. Ordinary $O$, calibration $C$ and synchronous $J$ measurements have conditional means $$\theta+b+U,\quad b+e+U,\quad(\theta+b+U,b+U).$$ Their prices are 1, 1 and 2.5 design units, respectively. These units are neither currency nor temperature. Joint component noises are $(A+D,A-D)/\sqrt2$. Extend the model so that ordinary residual $E$, calibration residual $F$ and standardized difference residual $D$ may depend jointly across purchases. Treat each standardized residual variance as one, with all off-diagonal residual correlations bounded in absolute value by $r$. This cap applies before adding $U$; it is not a bound on total observed correlation. Retain independent white $A$ and independent $U$ for the explicit Gaussian comparison. Each world is fixed before acquisition, not altered after a purchase. Figure 1 depicts the persistent factor correlations in one admissible member.

# An impossibility result for the full action menu

Take $E,F,D$ to share a persistent factor vector of covariance $rR$, adding independent unit-variance innovations scaled by $\sqrt{1-r}$. The positive definite $R$ has unit diagonal and third column $(1/\sqrt2,-.4\sqrt2,1)^\top$. This can be constructed by independent Gaussian variables $Z,Z_1,Z_2$: set the three factors to $(aZ+\sqrt{1-a^2}Z_1,cZ+\sqrt{1-c^2}Z_2,Z)$, with $a=1/\sqrt2,c=-.4\sqrt2$.

The following four oracle coordinates can generate every potential reading using fresh independent randomness: $$S=\theta+2b+2U,\quad
 W=\begin{pmatrix}\theta/2\\ e-\theta/2\\\theta/\sqrt2\end{pmatrix}+\sqrt r\,Z_R.$$ In particular the joint sum is $S+\sqrt2 A$ and the standardized joint difference is $W_3+\sqrt{1-r}\xi$. An adaptive transcript and its stopped report are post-processing of this oracle and private randomness. Compare the allowed tie $(.1,.2,-.1)$ with the separated state $(1.1,0,0)$. The mean differences of $S,W$ are $.6$ and $d=(.5,-.4,1/\sqrt2)^\top$. Because $d=Re_3/\sqrt2$, the squared Mahalanobis distance is $$H(r)=.36+\frac{1}{2r}.$$ The Gaussian likelihood ratio gives the exact two-law maximum power $\Phi(\sqrt{H(r)}-z_{.95})$ at one-sided size .05. The actual rule must also respect the other wrong sign at the tie, so this is an upper bound, not attainable power for the full task. At $r=.05$, the bound is .942238. In this uncertainty class no policy, regardless of purchase budget or stopping rule, can achieve .95 power when $$r>\frac{.5}{(2z_{.95})^2-.36}\simeq .0477912.$$ A shared tie $(.1,.2,0)$ with alternatives $(1.1,0,0)$ and $(-1.1,.2,0)$ allows a stronger obstruction. Using $a=1/\sqrt2,c=-1/\sqrt2$ yields distances squared $H_+=.36+.5/r$ and $H_-=1.44+.72/r$. At desired power .95 the two declaration probabilities at this tie must sum to at least $\Phi(z_{.95}-\sqrt{H_+})+\Phi(z_{.95}-\sqrt{H_-})$. The sum must be at most .05, requiring $r\lesssim .0459046$ for this comparison. The precise threshold is the unique root of that inequality at equality. At equality the two individually optimal likelihood-ratio rejection regions overlap, so even the root itself is infeasible (Supplement).

With independent persistent streams $R=I$ the corresponding bound has $.91/r$ in place of $.5/r$, giving threshold .0869800 and power at most .9237645 at $r=.10$ (Fig. 2). Allowing cross-channel dependence strengthens the obstruction. Neither fraction is estimated from instruments. A value below the threshold does not establish feasibility. The result expands Phase 19’s uncertainty class; its earlier conditional price bounds are not contradicted.

# Risk certification when a decision remains possible

For a prespecified library of potential contrasts $T_j$ with mean within $m_j$ of $\theta$ and joint covariance bound $v_j=\sup_{K\in\mathcal K}w_j^\top K w_j$, use sign-specific thresholds $.1+m_j+\sqrt{v_j}z_{1-a_{js}}$ with $\sum_{j,s}a_{js}\le.05$. For merely second-moment control replace the Gaussian quantile by $\sqrt{(1-a_{js})/a_{js}}$. The positive semidefinite set $\mathcal K$ constrains all entries jointly. The union bound over the entire finite family covers arbitrary selection and stopping without conditional independence. It does not protect an unregistered searched contrast or observations whose law is changed by the policy. An arbitrary abstention rule retains size, but cannot guarantee power.

For $n$ ordinary and $m$ calibration readings, subtract sample means. The common intercept cancels, $m_j=.1$, and the worst variance for the common cap is $4r+(1-r)(1/n+1/m)$. For $k$ joint differences, $m_j=0$ and the worst variance is $2r+2(1-r)/k$. Both envelopes are attained by valid persistent-factor constructions. A fixed, two-sided Gaussian look spends .025 per sign. A sufficient power criterion is $$\sqrt{v_j}(z_{.975}+z_{.95})\le 1-2m_j .$$ With balanced ordinary–calibration purchases or joint-only observations, enumerate the smallest counts satisfying the criterion. At $r=0$ the sufficient costs are 82 and 65, respectively; at $r=.01$ they are 430 and 87.5. These are conservative path caps, not improved expected-cost results relative to Phase 19. A two-stage schedule can reserve .01 for an early look and .04 for a terminal one, requiring .96 marginal power at the terminal look to allow earlier errors. Figure 3 compares certified cost upper bounds at matched risk and separated power. No globally optimal adaptive switching threshold has been proved. A missing calibration channel can use a registered joint fallback if its variance cap and budget remain valid; otherwise abstain.

A finite hard-cost oracle gives all maximum possible counts (even though their joint purchase would exceed the cap), together with $S$. Its simple-law power bound is conservative for all adaptive allocations (Fig. 5). Truncating any proposed policy at such a cap and applying Markov’s inequality gives an expected-cost lower bound; it does not match the upper bounds. In a restricted one-sided paired Gaussian design with an unrestricted common deterministic bias, the least-favourable covariance argument gives matching fixed-design bounds (Supplement). These operations use established Gaussian decision theory, finite-family error control and variance support optimization . We claim a model-specific full-menu obstruction, not a novel general minimax theorem.

# Can independent equipment exclude the impossible world?

Two rotating temperature instruments and two separately traced reference systems are required (Fig. 4). R1 supplies the correction and R2 remains sealed for prospective verification. The role register intentionally contains no serial numbers or certificates. Different instruments or laboratories alone do not prove statistical independence; uncertain standards, readout, time and bath effects can be shared. The five planned resets include device swaps, randomized order, thermal response, alignment, repeated plateaux, as-found checks, immutable raw logs and covariance bookkeeping. Five resets only assess process feasibility; they cannot validate 5% risk or reliably quantify rare faults. No instruments, quotations, measurements or pilot outcomes were available. A future frozen study must choose sample counts from independent variance estimates and obtain separate acquisition and calibration prices. Data from a pilot cannot be reused as confirmatory evidence. The design incorporates uncertainty propagation and traceability principles .

# Physical interpretation and limitations

The Yellow Sea presents a variable seasonal thermocline, cold water mass, mixed-layer depth and tidal fronts. Temporal offsets, thermal lag and instrument gain can be confounded with vertical heave, horizontal advection and mixing. Let measured tracer contrast be $z_t+m_t$. When a model posits retention $r_T$ (distinct from residual correlation $r$), the discrepancy between late and retained early values has physical departure plus $m_1-r_Tm_0$. For stacked errors the transformation of covariance is $AK A^\top$, not a sum of independent variances. A deterministic bound requires a justified joint set. It cannot be inferred from reanalysis residuals.

We reclassify adjacent cast pairs of the previously analyzed Argo float 6990659 . Using pressure averages over 8–20 minus 20–40 dbar and diagnostic tolerances 1 degree Celsius and 0.10 practical salinity, 22 of 41 pairs admit a common retention in $[0,1]$. Nine fail temperature alone, two salinity alone, five both and three admit each tracer separately but no common retention. At doubled tolerances all seven failures concern at least one tracer individually (Fig. 6). These overlaps and thresholds are descriptive, not independent binomial trials or certified uncertainty bounds. In the absence of independent current, tracer forcing and interface observations we do not infer a closed heat budget or actual exchange rate. The archival data are not independent validation of calibration assumptions; the four-region future holdout is untouched.

# Conclusion

The joint residual assumption is a decision-relevant scientific constraint. A proposed design cannot guarantee both target risks if its admissible worlds contain the constructed oracle counterexample. Excluding that world through independent instrumentation would be necessary, not sufficient. The results motivate an empirical programme rather than support a claim of observed ocean-wide uncertainty limits. General-interest publication remains premature pending independent metrology and physical evidence.

# Data availability

Analytic figure data and derived retrospective counts are in the Phase 20 source data directory. The source cast contrasts and raw profile archive are at the frozen Phase 19 parent, commit [4d8a433cfc44d](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/commit/4d8a433cfc44d071a43468c6ff13918d8ab23f30). The Argo provenance DOI is listed below. There are no new instrument or external holdout records. Procurement certificates and data release permissions must be obtained before formal measurement.

# Code availability

Code, proofs, instrument protocol, review records and the reproducibility script are archived with this internal manuscript in the Phase 20 repository directory. A durable release identifier has not been minted.

<div class="thebibliography">

9 Howard, S. R. et al. Time-uniform, nonparametric, nonasymptotic confidence sequences. *Ann. Stat.* (2021). [doi:10.1214/20-AOS1991](https://doi.org/10.1214/20-AOS1991). Fauß, M., Zoubir, A. M. & Poor, H. V. Minimax optimal sequential hypothesis tests for Markov processes. *Ann. Stat.* (2020). [doi:10.1214/19-AOS1899](https://doi.org/10.1214/19-AOS1899). Kaufmann, E., Cappé, O. & Garivier, A. On the complexity of best-arm identification in multi-armed bandit models. *JMLR* (2016). [Journal full text](https://jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf). Nitinawarat, S., Atia, G. K. & Veeravalli, V. V. Controlled sensing for multihypothesis testing. *IEEE Trans. Autom. Control* (2013). [doi:10.1109/TAC.2013.2261188](https://doi.org/10.1109/TAC.2013.2261188). Kim, S.-J. & Boyd, S. A minimax theorem with applications to machine learning, signal processing, and finance. *SIAM J. Optim.* (2008). [doi:10.1137/060677586](https://doi.org/10.1137/060677586). Simon, B. The Christoffel–Darboux kernel (2008). [doi:10.1090/pspum/079/2500498](https://doi.org/10.1090/pspum/079/2500498). JCGM 100:2008. Evaluation of measurement data—Guide to the expression of uncertainty in measurement. BIPM. Argo. Argo float data and metadata from Global Data Assembly Centre (Argo GDAC). [doi:10.17882/42182](https://doi.org/10.17882/42182).

</div>

<figure>
<embed src="figures/Fig1.pdf" />
<figcaption>Joint persistent factor structure. Positive definite correlation matrix of the constructed least-favourable oracle for the chosen simple pair. Entries are theoretical, not estimated. Total residual off-diagonal cap is <span class="math inline"><em>r</em></span>; displayed correlations are between persistent factors only.</figcaption>
</figure>

<figure>
<embed src="figures/Fig2.pdf" />
<figcaption>Full-menu oracle power bounds. One-sign curves are Gaussian likelihood-ratio bounds. The shared-tie curve bounds the minimum of the two separated correct-call probabilities by inversion of their common null risk budget. Vertical lines mark two sufficient impossibility cutoffs; horizontal dotted line is target power. No sampling uncertainty applies.</figcaption>
</figure>

<figure>
<embed src="figures/Fig3.pdf" />
<figcaption>Cost certificates. Balanced fixed ordinary–calibration (OC) or joint (J) designs and two-stage orders with six early purchases (pairs for OC). Values are upper bounds in design units for the separated states under 5% wrong-call, at least 95% correct-call and at most 5% abstention targets. Missing curves are designs not certified, rather than missing observations.</figcaption>
</figure>

<figure>
<embed src="figures/Fig4.pdf" />
<figcaption>Illustrative prospective bench schedule. A and B denote unregistered instrument roles, not identified equipment. Positions are swapped in each planned reset; the realized randomization must be frozen before measurement. Reference 1 calibrates, reference 2 is sealed. No observed performance is shown.</figcaption>
</figure>

<figure>
<embed src="figures/Fig5.pdf" />
<figcaption>Power ceilings under finite hard purchase cap. The stronger oracle is allowed the maximum counts of every type simultaneously as well as the exact joint sum mean. The bounds need not be sharp for feasible adaptive schedules. Curves are theoretical.</figcaption>
</figure>

<figure>
<embed src="figures/Fig6.pdf" />
<figcaption>Retrospective constraint screen. Adjacent eligible cast pairs of Argo 6990659, 2024. Lower edge of deep pressure bin is 40, 50 or 60 dbar. Allowance scale multiplies 1 degree Celsius and 0.10 practical salinity. Categories are mutually exclusive. Pairs overlap; no independent replicate confidence intervals or calibrated coverage can be inferred.</figcaption>
</figure>
