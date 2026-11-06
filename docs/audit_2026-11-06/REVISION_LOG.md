# Scientific revision record, 6 November 2026

Starting remote review commit: `4a1fcf02e14f8c56d19136080b68ed38819c630a`. Initial local files matched all 336 remote blobs. Original manuscript snapshots are in `before/`; initial data and code hashes are in `initial_inventory.csv`.

| Location | Previous interpretation or omission | Revision and reason |
|---|---|---|
| Title and abstract | Short-range “forecast skill”; release latency acknowledged only generally | Explicit retrospective prediction. Final OISST's centred correction window and delayed availability mean date-limited code does not establish an issue-time information set. |
| §2.1–2.2 | Generic NOAA monthly subsets and origin “observations” | Actual PSL annual-file subsets and retrieved versions; separate analysis date from observation/production date; all three leads bounded. |
| §2.4, S16 | Possible input overlap without a concrete record trace | Report24 accepted records from one platform/day matching the archived ICOADS candidate stream. FinalOISST acceptance remains unresolved; no independent subset claimed. |
| §2.4, S10/S16 | Accepted depth not explicit; type terminology and per-day weighting could be misread | State absent depth for actual type2/type4 records; coastal-moored classification; distinguish platform-day total weighting from within-day loss composition. |
| §2.4/S16 | Monitoring notice already present, file-finality convention unstated | Retain provider monitoring notice; disclose June2025 fv00.0. Do not invalidate or replace records based solely on suffix. |
| S16 | Additional exact duplicate handling not reported | Actual12/5 excess records; all240 sensitivity comparisons; unchanged original results; no inferred general error bound. |
| §3.9/4.10, S17 | No complete numerical sensitivity section in the starting manuscript | Add pre-saved repeat/equivalent-arithmetic/ULP experiments;180 regional fits/360scores plus21 spatial fits/126scores, all distributions and adverse rank change. |
| Abstract, §4.10, S17–S18, Conclusion | Stored-score/reconstruction statements could imply all-model reproduction | Distinguish replay, fixed-preprocessing refit and upstream reconstruction. Nine heat/wind cases differ after preprocessing re-estimation; archived preprocessing recovers trees/predictions. Historical coefficient origin unresolved. |
| §4.10/S17 | Aggregate stability could hide local differences | Separate0.1313°C regional /0.0600°C grid maxima fromRMSE changes; report close ranking change; finite probes never global bounds. |
| §4.10/S17 | Numerical effect not compared with claimed gain | Same-sample primary nighttime30day gap~0.15985°C vsmaxnumericalRMSE change0.0005584°C. Other close regional comparisons have larger relative sensitivity and uncertain skill. |
| §5.1/5.4, Conclusion | Strong one-day forecasting inference | Retain the archive-score difference and original uncertainty; withdraw any operational interpretation. Dependence effect direction/magnitude is unestimated. |
| Introduction/§5.3 | Detailed mechanism attribution toLiu2026 | Retain only reported reemergence topic; full text unavailable in this audit. No external physical mechanism inferred for these models. |
| Data/code availability | General public-source/reproducibility language | Add per-model matrix and separate software/data permissions, local vs publicly shareable material, unresolved declarations. |
| Document assembly | Missing direct hashes oftemplates/mainreportwriter inassemblyaudit | Record both source-template hashes, reference-list hash andpublication-report software hash. Results are not refit during manuscript assembly. |

No original score table, forecast archive, frozen scientific protocol, adverse result or primary inference family was replaced. New inferential intervals are labelled descriptive and are not pooled into old Holm families. The additions chiefly concern scientific scope and methods disclosure; this is not presented as a final whole-manuscript stylistic or journal-format approval.

Detailed evidence mapping: `CLAIMS.md`. Per-article reading status: `LITERATURE_CHECK.md`. Author decisions and truthful AI-use draft: `AUTHOR_REVIEW_zh.md`. Source/HTML/PDF hashes and page review are retained in `pdf/`.
