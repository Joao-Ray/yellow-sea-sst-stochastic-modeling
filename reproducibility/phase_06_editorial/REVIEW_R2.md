# Phase 6 round 2: paired product-switch audit

Reviewed the cloud release at [f0816e4](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/f0816e4539be1eae88c6238bd9d94d1cbc862bf3/reproducibility/phase_06_scientific_breakthrough/README.md), separately from the earlier editorial candidate. Audit code, table and SVG below use the released daily arrays; no models were refit. This is supplementary revision material for the cloud candidate, not an edit to the cloud manuscript.

## What changes in the Results section

> With local-history scaling, the Mediterranean point contrast (Ridge minus ExtraTrees MSE) changed from +0.069 °C² against OISST to −0.073 °C² against OSTIA on the same 36 cells and 1,096 dates. In a paired circular-block bootstrap, the product switch moved the contrast by −0.142 °C² (pointwise 95% interval: −0.241 to −0.061 °C², 60-day blocks). The individual OISST interval [−0.152, +0.276] and OSTIA interval [−0.292, +0.126] both included zero. These data support a product-dependent change in the contrast in this exploratory comparison, not a confirmed sign reversal or a latent winner.

The paired shift also excludes zero with 30-day and 90-day blocks, individually. This is a retrospective, post-release diagnostic across multiple comparisons; the intervals are pointwise, do not propagate measurement error, and do not establish an independent observation source or time transfer. The two products remain distinct proxies. The original paper's primary, Holm-adjusted endpoints are unchanged.

## Methods and reproduction

Resample 1,096 calendar dates in circular blocks, using the same blocks for both product contrasts and then estimating the mean difference. Block lengths: 30, 60 and 90 days; 4,999 draws each, deterministic pseudorandom seeds recorded in the script. All 12 point means reproduce the [released table](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/f0816e4539be1eae88c6238bd9d94d1cbc862bf3/reproducibility/phase_06_scientific_breakthrough/results/cross_region.csv) to 1e-10. Source: [pinned daily table](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/f0816e4539be1eae88c6238bd9d94d1cbc862bf3/reproducibility/phase_06_scientific_breakthrough/results/region_daily.csv), use the original `region_daily.csv` with run command `node paired_product_r2.mjs /path/to/region_daily.csv .`. See [table](PAIRED_PRODUCT_R2.csv) and [vector figure](Figure_R2_Mediterranean.svg).

## Decision risk: what is still unproven

In the released persistent null simulation, fixed-bandwidth reference and reference-plus-bias give 4.03% and 4.72% false declarations, with upper ends of the reported pointwise intervals of 5.72% and 6.53%. At a simulated advantage of +0.30 °C², the corresponding correct-declaration rates are 15.97% and 20.28%. The difference cannot establish higher power at equal risk: the two observed risks differ, their uncertainty crosses the 5% cap, and paired replicate-level decisions are not in the published summary. To compare power at matched risk, fix a calibration budget and false-declaration target, calibrate on independent paths, then compare paired test paths across separately held stress regimes.

## Internal Nature-style screening

Cloud candidate: **68/100** (question/reach 16/20; originality 13/20; validation 14/25; physics 9/15; presentation 16/20). Not an editorial decision, and no new independent reference or closed heat budget. The main narrative is approximately **2,361 words** (abstract through Discussion, headings not counted), so prioritize a stronger validation chain over adding length. Eight plates are heavy for this text footprint: move the synthetic latent-truth and network-design plates to Extended Data unless they support the lead claim. Prefer the matched paired contrast display over a proxy-switch claim inferred from the signs alone. [Nature Article format](https://www.nature.com/nature/for-authors/formatting-guide).
