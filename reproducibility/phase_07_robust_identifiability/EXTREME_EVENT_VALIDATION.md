# Extreme-event archive validation

Paired the original methods exactly by day and group, then resampled 30-day circular calendar blocks with 3,999 draws separately by year. The coverage estimand weights by eligible cell-days. The paired score estimand averages the released daily area-weighted interval score over contributing calendar dates. It differs from the original summary score averaged across target cell-days. Overall, warm, and cold rows and six methods are retained. For the descriptive one-sided cold decision, a miss counts as two loss units, while a warm or overall miss counts as one. This loss reflects misses only and cannot replace the proper interval score or a costed detection study.

| Window | Method | Cold coverage | Coverage difference versus fixed, 95% | Mean width | Daily score difference, 95% |
| --- | --- | ---: | --- | ---: | --- |
| 2025 | Fixed | 83.74% | Reference | 6.51°C | Reference |
| 2025 | Block maximum | 92.18% | +8.44 pp [2.59, 18.92] | 9.57°C | +2.09 [−0.66, +4.44] |
| 2025 | State quantile | 68.98% | −14.76 pp [−22.08, −3.30] | 6.13°C | +2.04 [+0.58, +3.75] |
| 2026 partial | Fixed | 95.67% | Reference | 6.68°C | Reference |
| 2026 partial | Block maximum | 96.65% | +0.98 pp [−1.62, +3.77] | 8.89°C | +2.78 [+1.67, +4.24] |

No non-reference candidate clears the joint numerical gate. The 2025 coverage gain is accompanied by a wider interval and an upper paired score bound above zero. The two archives were already seen, so neither is a newly independent validation. Physics-conditioned calibration remains a candidate for a future frozen test. No raw event-specific hindcast vectors were fabricated from an aggregated score table.

[All 36 method/group/year evaluations](results/extreme_paired_replay.csv) · [Archived observation and forecast-derived daily scores](../phase_06_scientific_breakthrough/results/extreme_daily.csv) · [Frozen criteria](configs/PROTOCOL.json)
