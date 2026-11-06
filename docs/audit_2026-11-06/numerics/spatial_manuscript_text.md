# Proposed manuscript wording from completed source EOF experiment

## Methods / supplement

A retrospective numerical audit used the published seasonal field as its reference and kept the EOF basis, training period, selected hyperparameters, random seed and two-worker tree setting fixed. We repeated each 1-, 7- and 30-day fit in the same environment, evaluated an algebraically equivalent ordering of the seasonal sum, and moved either the first fixed-cell seasonal intercept or all cell intercepts by one representable double-precision step in each direction. These seven implementations produced 21 fits and 126 scores across the full OISST grid and both AMSR2 passes in 2023–2025 and January–August 2026. Every original scoring date and cell mask was retained. Paired circular calendar blocks of 30 and 60 days (1,999 resamples) provided pointwise descriptive intervals, with the spatially weighted loss kept intact within each date. The protocol was saved before these runs; it was not a prospective scientific preregistration.

## Results / limitations

The repeated fit reproduced the original stored forecasts. Deliberate numerical variants changed some tree structures despite identical float32 training inputs: the first training differences occurred in double-precision target increments and their normalization. Across these tests, the largest stored grid forecast change was 0.0600 °C and the largest absolute aggregate RMSE change was 0.00134 °C. One close afternoon 7-day ranking changed from third to second; no tested model–baseline advantage changed sign. In the principal 2023–2025 nighttime 30-day comparison, relative RMSE reduction against grid anomaly persistence ranged from 7.602% to 7.644% (original 7.617%), and all corresponding pointwise block intervals remained above zero. These finite local probes support this particular aggregate comparison; they do not establish stability of every forecast, test refitting the EOF basis, or bound all possible implementation differences. They also do not identify the source of the unlocated historical 18-comparison numerical result.

## Evidence

`spatial_protocol.json`, `spatial_summary.json`, `spatial_scores.csv`, `spatial_paired_intervals.csv`, `spatial_rankings.csv`, `spatial_trace.json` and `spatial_training_target_trace.json`. The numerical observations above are from the completed 2026-11-06 audit and must not be substituted for the user's unlocated historical approximately 0.115 °C / 0.0033 °C figures.
