# When can we trust ocean forecast rankings?

## Historical verification

We recovered the frozen forecast archive and verified its digest against the historical protocol. On the 1,002 eligible nights in 2023–2025, the archived 30-day ExtraTrees forecasts reduced root mean squared error by 0.262% relative to EOF-AR. The mean squared error contrast (EOF-AR minus ExtraTrees) was 0.0197 °C² (Bartlett HAC standard error 0.1606, two-sided p = 0.902). The earlier reconstruction yielded 0.237%. Neither analysis establishes equivalence. The winter-minus-summer contrast was 1.2834 °C² in the archive and 1.2945 °C² in the reconstruction.

## What observations rule out

The held-platform sample provides a falsification check that does not require treating a buoy as error-free. Any common temperature field must be at least as close to the two products in aggregate as their separation requires by the triangle inequality. Their held-out RMS separation reached 3.066 °C, whereas the two calibration limits summed to 2.401 °C. Their joint interpretation therefore failed. On the earlier sensitivity grid, 78 of 624 specifications were infeasible. All 546 remaining sampling envelopes included zero. The scenarios share observations and do not constitute independent replications.

Coverage also changed the target of evaluation. Of 651 cells, 288 never contributed a valid night under the scoring rule. Even granting exact observed temperatures, permitting values between −3 and 35 °C elsewhere yielded a full-calendar contrast interval of [−17.44, 12.06] °C². Its width measures the consequences of the stipulated range and forecast disagreement. It does not estimate measurement accuracy.

## Controlled experiments

Across fourteen synthetic designs we generated 70,000 evaluation paths and 28,000 additional null paths. In a three-year null design with monthly autoregression 0.95, the naive paired rule declared a winner in 79.58% of trials (Wilson interval 78.44–80.67%). The approximate joint envelope reduced this fraction to 1.64% while withholding a decision in 98.36%. Under calibration shift, unequal-radius intersection covered the population contrast in only 4.20% of trials. These failures preclude interpreting the empirical envelopes as calibrated confidence sets.

## Geographic transfer

We fixed two compact tiles and the primary contrast before computing their scores. The comparison used pooled ridge regression and ExtraTrees with identical lagged and seasonal predictors, distinct from the historical EOF comparison. Both tiles had complete analysis coverage over 1,096 verification days. With no local training history, ridge minus tree MSE was −4.411 °C² in the North Sea (36 cells, marginal block interval −6.959 to −2.037, Holm p = 0.0004) and −19.299 °C² in the central equatorial Pacific (49 cells, −28.631 to −10.675, Holm p = 0.0008). The corresponding tree RMSEs were 3.195 and 6.201 °C. Both methods had large absolute errors in the Pacific. A relative advantage therefore provides little evidence of useful forecast skill.

Using local training-period means and standard deviations changed the contrasts to +0.157 and +0.187 °C². Fitting locally yielded +0.242 and −0.202 °C². Replacing OISST with OSTIA preserved all six pooled signs. In the Pacific, the direct contrast changed from −33.951 °C² in December–February to +1.553 °C² in June–August. The seasonal contrast suggests a failure of the transferred annual cycle, although this mechanism was not isolated. The secondary contrasts are exploratory. Shared inputs, dependence between adjacent cells and the use of archived analyses limit interpretation. Neither tile represents its entire basin.

## Physical and event diagnostics

Across monthly depth strata, mean absolute daily OISST changes were 0.215 and 0.198 °C in the shallower and deeper groups. The observed product gap was smaller in the higher-gradient stratum. Neither pattern identifies a causal effect. Using a 1991–2020 seasonal reference and a separate 2023 interval calibration, seasonal calibration improved summer coverage from 78.87% to 81.71% in 2024–2025, while cold-event coverage fell from 71.43% to 69.23% despite wider intervals. Fixed historical thresholds retain the contribution of secular warming.
