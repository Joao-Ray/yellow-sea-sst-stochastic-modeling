# Phase 6 | Three OISST cutoff-window probes

19 December 2026 UTC. This was a completed, read-only staging check for the [frozen Phase 3 protocol](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/f0816e4539be1eae88c6238bd9d94d1cbc862bf3/reproducibility/phase_03_empirical/PROSPECTIVE_PROTOCOL.json). No forecasts, cohort start, scoring, or protocol changes.

Each probe requested the exact day-minus-16 named final OISST v2.1 AVHRR daily file from [NOAA NCEI](https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/), plus the same-day preliminary file and the known 28 November final as controls. All times below are observed request/retrieval times, not nominal wake times.

| Probe (UTC) | Required UTC data date | Exact final | Preliminary control | Historical final control | Interpretation |
| --- | --- | --- | --- | --- | --- |
| 17 Dec 18:07:05–43 | 1 Dec | 503 | 503 | 503 | Gateway upstream timeout, publication status inconclusive |
| 18 Dec 18:02:00–05 | 2 Dec | 404 | 200, 1,545,812 bytes | 200 | Exact final not retrievable from the tested endpoint at that time |
| 19 Dec 18:04:53–59 | 3 Dec | 404 | 200, 1,545,649 bytes | 200 | Exact final not retrievable from the tested endpoint at that time |

The two positive-control responses on 18 and 19 December were recognized as HDF5/netCDF files. Preliminary SHA-256 values were `0c594e7c129c6e56206466a90f14d39e514e3f0a7fce358a8c77976186dbc9e8` and `42e2f714e052f6f1bf543952ac025c9fe08bd61ef58007101760bf390f99c1ca`, respectively. The historical control was identical both days: `e6255fe783873fb298bd56355426a529375bb8c24a8108658c79e0ea9ce2f2c7`. The two direct 404s were actual HTML not-found responses rather than timeout bodies.

**Operational implication.** The current direct fetch cannot be assumed to provide the required final input on time. Two probes establish endpoint-specific unavailability at the sampled instants, not sustained absence throughout either 15-minute window, first-publication time, global unavailability, or a long-run miss rate. Keep “transport failure” separate from “not found while controls work” in the gap log. If a valid exact final file cannot be verified in an eligible future window, record the missing issue without substituting preliminary data or backfilling. Do not change the frozen design based on this check. The three-probe schedule has ended.

[R6 initial readiness audit](PROSPECTIVE_READINESS_R6.md) · [Phase 7 successful historical staging rehearsal](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling/blob/0e686ff98751e06ed1f74c9bb97fe9e93f6df0d6/reproducibility/phase_07_robust_identifiability/PROSPECTIVE_READINESS.md).
