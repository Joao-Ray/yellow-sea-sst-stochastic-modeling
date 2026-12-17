# Figure audit

Baseline inspected at commit 34cfbb5af255d0cbb60d4066c77bd242594f31f2. Inspection included the nine-page manuscript PDF, seven standalone plates, the figure build script and contract, all seven plotted NPZ objects, the statistical tables and their generators. The seven original plates and final eight plates were rendered. The before/after PDF retains every prior panel group over eight comparison sheets. [Data and hash manifest](FIGURE_DATA_MANIFEST.csv)

## Before and after

| Original | Finding at print size and scientific limit | Reconstructed result | Remaining limitation |
|---|---|---|---|
| F1 | Three tiny crops provide little orientation. The plotted gradient uses fixed distances, geographic labels repeat, and detached square markers read like isolated observations. | F1 adds projected physical context, native depth and velocity, geodesic gradients and actual grid support. F2 locates same-date errors and product disagreements. | The hydrographic fields describe context. Independent dynamical attribution would need other evidence. |
| F2 | Point clouds and a scalar curve obscure the risk–power trade-off. The dashed count guide was 325 although the minimum exact count was 327. | F5 preserves the exact cost distribution and computes matched Gaussian cost and risk surfaces with explicit risk and power targets. | The archive benchmark requires hindsight. Gaussian thresholds apply at fixed sample size. |
| F3 | Displays one mode and the five-mode fit although text highlights 20 modes. Detached marks obscure the model grid. | F3 computes a rank-20 field from 24 selected readings, verifies rank five and separates projection, model-conditional uncertainty and empirical coverage. | Archive temperatures and simulated readings lack independent observation validation. |
| F4 | Three frames show movement but omit the spatial distribution of uncertainty and the decision outcome. | F4 shows five dates, two virtual paths, loss sensitivity, feasible widths and 31 score intervals. | The spatial example uses one virtual path. The full virtual network abstains on every sampled day. |
| F5 | Three isolated summaries conceal budget and stopping information and rare-error uncertainty. | F6 adds budget curves, exact pointwise intervals, a cost distribution and the original shifted and unshifted comparisons. | The archive-input budget replay preserves differences against the original frozen-input endpoint. |
| F6 | Three heatmaps repeat the paired columns in the single-direction simulator and obscure quantitative false risk. | F6f keeps the four focal stress cases and count-derived false-declaration intervals. The full stress table remains present in Phase 10. | Synthetic failure modes do not estimate frequencies in real observing systems. |
| F7 | Small detached point grids have no geographic context and no uncertainty measure for the network. | F8 locates actual windows within broad same-time HYCOM fields and retains the 95% target, abstentions and cost. | The regions have been examined previously. A retrospective contrast cannot establish general transfer. |
| No dedicated seasonal plate | No complete year of native monthly temperatures or paired vertical diagnostics. | F7 shows 12 monthly departures with fixed scale and winter/summer T/S/sigma-0 profiles. | Single-year departures provide descriptive context. Heat-budget closure and causal attribution remain outstanding. |

## Scientific checks

- The NOAA 2023 OISST input SHA-256 matches the Phase 7 frozen archive. The original rank-five 24 sites and temperature predictions replay to a maximum difference of 1.42 × 10⁻¹⁴ °C. The rank-20 fit uses only the selected noisy temperature readings and paired calibration.
- Figure 2 verifies both original residual arrays, documents nearest-native-centre matching and retains 624 complete triplets out of 651 forecast centres. All 624 fall inside the displayed product-difference histogram bounds. Median OSTIA minus OISST is +0.670 °C. Median HYCOM minus OISST is −0.183 °C.
- Figure 4 matches HYCOM cells within 10 km and replays the accepted simulated measurements. The deep profile and a ship report arriving after the deadline do not inform the surface score. All displayed intervals contain the model reference and intersect the practical tie band.
- Figure 5 checks the 5% risk equality at each computed threshold. Grey marks a joint power and risk target unachieved within budget. The Gaussian scalar effect has units of °C. The distinct archived field loss contrast has units of °C².
- Figure 6 uses matched 5,000-path simulations and budget prefixes of the 32-unit policy. Raw shifted replay error is 19.42% versus 24.96% in Phase 10. Paired adaptive replay error is 0.04% versus the original 0.10%. Full endpoint differences accompany both curves and summary tables.
- Figure 8 retains 351/365 (96.16%) versus 340/365 (93.15%) empirical coverage and 100% virtual network abstention in both tiles. The daily archive is serially dependent. No unsupported independent-binomial coverage intervals were added.

## Visual review

Every plate was reviewed in its 183 mm rendering, grayscale and at 89 mm reduction. The dense figures are designed for double-column reproduction. Simple reduction to 89 mm gives labels too small for print. Nature Figure blocking alignment was applied to comparable axes. The two F8 exemptions cover conformal scale differences between the geographic panels and the intentionally wider right statistics column. Raw PDF collision logs flag some large path/image bounding boxes; the rendered figures and final manuscript identify any unresolved visual concerns. The revisions moved F5 bars clear of titles, clipped the coastline polygons to regional views, protected the F4 velocity key, rasterized only filled data grids to avoid PDF seams and aligned the final score interval with its map block. [Visual review record](logs/VISUAL_REVIEW.md)

## Scope

ETOPO1, HYCOM, GLORYS12 and existing OSTIA support the physical context. The study lacks the collocated terms for an independent high-resolution heat budget and adds no new field observations or prospective predictions. The referenced JAMES article was verified through DOI metadata and two author-deposited OSSE figures were inspected. Publisher and institutional requests for the published Figure 1 returned HTTP 403. [Design references](FIGURE_DESIGN_REFERENCES.md)
