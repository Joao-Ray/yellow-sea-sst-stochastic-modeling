# Manuscript claims and evidence boundaries

Audit date: 6 November 2026. “Confirmed” below refers to the stated check and scope, not to truth of all observations or independent validation of the entire study. Numerical status is supplemented by the reproduction matrix and numerical reports. All original adverse results remain reported. The previous review version is retained in `before/`.

| ID / manuscript location | Claim examined | Supporting result / location | Applicable scope and literature | Audit disposition |
|---|---|---|---|---|
| C01 Title, Abstract, §2.2, §5.1, Conclusion | Forecast improvement can be interpreted operationally | `provenance/official_evidence.csv`; Huang2021 §2 p2926; release latency; `reproduction/LEAKAGE_AND_AVAILABILITY.md` | Final-archive inputs; no as-issued inputs reconstructed | **Narrowed** throughout to retrospective prediction. Actual ranking effect of final-analysis information not estimated. |
| C02 Abstract, §4.1, Table1 | 2026 regional gains 21.1%, 2.4%, −16.2% | `paper/validation/metrics.csv`; current annual/pooled rescoring and regional prediction replay | 243 dates Jan–Aug2026, Yellow–Bohai regional target and specified baseline | **Confirmed computationally** within recorded precision; thirty-day adverse estimate retained; no operational guarantee. |
| C03 Abstract, §4.1, Table1 | Original AMSR2 gains are small and uncertain | `paper/independent/metrics.csv`; original intervals; `paper/submission/results/primary_inference.csv` | Nighttime matched offshore support; 225 dates; 30/60-day choice differs | **Bounded**. Original30-day intervals retained; near-zero secondary interval does not establish robust external superiority. |
| C04 Abstract, §4.5, Table5 | Source spatial tree30-day gain about7.6% | `paper/confirmation/results/metrics.csv`, `primary_inference.csv`; current sequence rebuild and `numerics/spatial_*` | 2023–25 nighttime AMSR2; fixed grid anomaly baseline; original9-comparison family | **Retained narrowly**. Original adjusted inference and new descriptive perturbation intervals are separate. Neither proves independence or live forecasting. |
| C05 §2.1 | 651 fixed cells and6087 complete dates | `reproduction/raw_to_regional_checks.csv`; acquisition hashes; fixed masks | Polygon includes Bohai; original acquired44×44 box; no broad Yellow Sea naming substitution | **Confirmed from cached raw inputs**, acquisition itself not completely repeated. |
| C06 §2.2 and Methods | Training/selection/calibration separated | `configs/*`; `reproduction/future_input_mutation.csv` and code-line audit | Parameter boundaries and inspected origin-limited features; deterministic future calendar is known | **Confirmed in tested code paths**, distinct from input product availability and scientific hindsight. |
| C07 §2.3 | Independent-instrument AMSR2 | Provider v8.2 documentation and archived extraction checks | Separate microwave instrument, shared Reynolds drift reference, limited sampled support | **Terminology bounded**; never full statistical independence. Full-file historical decoding check is not new ocean-truth verification. |
| C08 §2.4, §4.6, §5.4, Conclusion | Buoy records are statistically independent truth | `provenance/platform_trace.csv`, `icoads_probe_summary.json`, original iQuam protocols | Shared QC; upstream archive match for one platform/day; final OISST use unresolved | **Rejected**. Separate thermometric observations can support descriptive matched comparisons, not an independent error standard. |
| C09 §2.4, S10/S16 | Known depth, matching precision and duplicate handling | `provenance/probe_202301_metadata.json`, matching code, `duplicate_sensitivity_changes.csv` | Type2/4 accepted records lack depth; sameUTCday/nearest≤20km; no extra dedup in original pipeline | **Clarified** and dedup tested separately. No fabricated0.2m depth or temporal simultaneity. |
| C10 §2.4, S10 | Files imply unchanged quality monitoring | iQuam official notice and monthly version trace | Human monitoring ended31May2025; June2025 chosen fv00.0 file; automated flags retained | **Limited**. File availability neither establishes human review nor proves invalidity. |
| C11 §3.1–3.3, §4.2, Figure1, S6 | Regional averaging alone explains all RMSE gaps | Matched aggregation identity; `identity_checks.json` | Same cells,weights,dates; regional forecast must be weighted mean of the same field forecast | **Not supported across different supports**. Same-support algebra retained; causal attribution removed. |
| C12 §3.3, §4.3, Tables3–4, Figure2 | Loss/relative-advantage identities and sign reversal | `identity_checks.json`, `verified_advantage_identity.csv`;6600 archived daily rows each | Exact arithmetic within floating precision; shared support | **Confirmed from daily terms**. No true-error partition, irreducible floor or uniquely identified instrument bias. |
| C13 §3.4, §4.4, S4, FigureS2 | Bootstrap handles all dependence and selection | Fixed date-paired circular-block code and stored inference | Whole daily spatial sample retained;30/60day blocks; approximate stationarity; prior outcomes seen | **Assumption limited**. Pointwise intervals not simultaneous; no universal independence/effective sample claim. |
| C14 §4.4, Figure4, S3–S5 | Seasonal uniformity and calibrated coverage | `paper/submission/results/seasonal_scores.csv`, `interval_diagnostics.csv` | Jan–Aug2026 lacksSON andDec; seasonal prediction coverage differs | **Adverse seasonal cases retained**; nominal95% calibration is not guaranteed future coverage. |
| C15 §3.5, §4.5, Figures5/S3–S5 | All spatial models improve at all leads/years | Complete confirmation metrics and yearly scores | Seven models and three leads; differing annual outcomes | **Rejected as general claim**. All model/lead/year rows retained. |
| C16 §3.6, §4.7, Figure6/Table7 | Heat/wind ablations prove atmospheric forcing unimportant | Process-transfer metrics and36-contrast family | Coarse past NCEP fields; lagged meanvector not windstress; no future forcing | **Rejected physically**. No multiplicity-supported gain only for tested features/models. |
| C17 §2.5, §4.7–4.9, Figure8/Table9 | Full Eastern China Sea/general geographical transfer |230cell cached northern intersection and destination complete outcomes | Adjacent region, local seasonal history needed; no basin-wide or distant-regime test | **Narrowed explicitly**. Negative destination results remain. |
| C18 §3.7, §4.8, Table8/Figure7 | Complex anomaly models outperform simple decay | Expanded-selection metrics, baseline intervals, partial2026 failures | Source-selected candidates; one lower-edge choice remains; destination local history used | **General superiority rejected**. Different baselines' intervals not substituted. |
| C19 §4.9, Table9/Figure8, TableS18 | Destination30-day degradation | Full18-comparison original inference, current stored prediction/scoring checks | Negative gain with small adjustedp means deterioration; satellite and buoy have different supports | **Retained**. Buoy adds no new significance claim. |
| C20 S15, FigureS11/TablesS20–S21 | Platform-removal ranges quantify statistical uncertainty | `paper/buoy_robustness/results/*`, 16734 deletion contrasts, retained-date references | Different sampling support; same-day reference; two weighting estimands | **Not confidence intervals**. Concentration and whole-type coverage losses explicit; no independent observations added. |
| C21 §5.3, Conclusion | AR memory establishes reemergence/heat-budget mechanism | Surface associations only; cited reemergence literature | No subsurface,advection,entrainment or mixed-layer closure measured | **Mechanistic claim excluded**. Detailed Liu2026 full-text attribution still pending, see `LITERATURE_CHECK.md`. |
| C22 New numerical audit/S17 | One-ULP results are a global stability bound or explain original discrepancy | Two pre-run protocols; complete `numerics/` scores,traces,paired intervals | Local selected perturbations and fixedEOF basis; historical18-group source unlocated | **Rejected**. Runs, equivalent arithmetic and intentional perturbations interpreted separately; current limits reported. |
| C23 S8/S13/S18, Availability | All models and environments fully reproduced | `reproduction/reproduction_matrix.csv`; status per check/phase | Summaries, stored replay, fixed-setting refit, search and raw reconstruction differ | **Replaced by per-model acceptance**. Historical blanket claim withdrawn; failed and unrun cells retained. |
| C24 Data/code availability and declarations | Open download means permission to redistribute; authors approved | `provenance/data_permissions.csv`; `AUTHOR_REVIEW_zh.md` | SoftwareMIT separate; provider terms; authors/journal not confirmed | **Not asserted**. Source-only material excludes provider observations; no fabricated author declarations. |

## Caption-by-caption scope review

| Caption | Verified interpretation / retained limit |
|---|---|
| Figure1 | Four targets with different vertical scales/support; bottom panels share sampling; regional advantage not local accuracy. |
| Figure2 | Signed components and total; negative interaction retained; no external error floor. |
| Figure3 | Available cell/date map only; unobserved coast excluded; mapped cells not replicates. |
| Figure4 |2026 has noSON and incompleteDJF; historic seasonal exposure differs. |
| Figure5 | Common support within panels; knownOISST vs later-acquiredAMSR2 chronology retained. |
| Figure6 | Past-feature ablation; pointwise intervals;36-comparison archived family; no causality. |
| Figure7 | Both families/leads/periods, local training climate, failure cases; connecting lines do not interpolate untested leads. |
| Figure8 | Satellite matched targets share support; buoy uses different point/dateweights; fixed decay is statistical. |
| FigureS1 | Training covariance modes, arbitrary sign convention; no assigned circulation mechanisms. |
| FigureS2 | Two block choices, short seasonally changing sample; stationarity not proven. |
| FigureS3 | Annual descriptive skill; negative years retained; no annual significance claims. |
| FigureS4 | Pointwise intervals separate from Holm-adjusted tests. |
| FigureS5 | Acquisition complete differs from usable geophysical coverage; missing values not imputed. |
| FigureS6 | Buoy observing support; repeated platforms and missing months constrain interpretation. |
| FigureS7 | Source/destination masks and seasonality; northernECS intersection not wholebasin. |
| FigureS8 | Original regional transfer failures and same-product comparisons remain visible. |
| FigureS9 | Expanded source search; candidate bounds not eliminated universally. |
| FigureS10 | Monthly destination coverage gates do not imply missing-at-random or independent platforms. |
| FigureS11 | Empirical removal ranges and changed support, not confidence intervals; panel scales differ. |

The caption review checks evidence scope and consistency with stored figures/results. It does not imply that every historical plotting pipeline or every cited full article was independently regenerated. The PDF page review separately records layout and version checks.
