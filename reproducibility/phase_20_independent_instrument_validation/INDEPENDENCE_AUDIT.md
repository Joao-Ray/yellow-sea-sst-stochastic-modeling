# Phase 20 | metrology independence review

**Independent simulated technical review. Decision: hold.** No independent reference pair is substantiated by the empty role register. Do not issue an uncertainty certificate, convert an error standard deviation to a deterministic bound or claim field validation. A traceable result can still have a shared error with a second traceable result.

| Threat | Required evidence before use | Current result |
|---|---|---|
| Device alias, shared acquisition card or clock | Serial and logger map, wiring, firmware, independent clock comparison | Unknown |
| R1 and R2 share transfer standards, correction fits, laboratory runs or upstream calibration | Certificate graph to standards, covariance and recalibration history, comparison records | Unknown |
| R2 leaks into bath control or decision | Access-control and release logs, immutable policy outputs before unsealing | Unknown |
| Carryover between resets | Remount, power, thermal and drift records plus between-day dependence assessment | Unknown |
| Spatial/time mismatch and common bath gradients | Position crossover, response curves, surveyed depth and UTC logs | Unknown |
| Marine product overlap | Device aliases, deployment and producer ingestion, bias correction and QC manifests | Unknown |

Trace the graph from every probe to every contributing standard and readout. A shared definition of the temperature unit does not itself introduce covariance. A shared uncertain transfer does. For an error difference the variance is u1² + u2² − 2ρu1u2. With unknown correlation the conservative maximum standard uncertainty is u1 + u2. A common offset can cancel entirely in a difference and remain invisible in absolute error. A hidden common component cannot be estimated by adding within-bath repetitions. Document a separate bound or leave the absolute target unresolved. Preserve both the metrology and marine data-lineage gates even when one passes.

## External basis checked

- [NIST metrological traceability](https://www.nist.gov/glossary-term/45261) links traceability to a documented calibration chain and uncertainty contributions.
- [JCGM 100:2008, §5.2](https://www.bipm.org/documents/20126/20763265/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6) treats covariance in uncertainty propagation.
- [NIST engineering statistics handbook, thermometers in a bath](https://itl.nist.gov/div898/handbook/mpc/section3/mpc346.htm) describes reference checks for bath drift. The proposed electronic crossover, timings and acceptance gates are project choices.
- [Guidelines for monitoring of salinity and temperature using CTD, §4.1.1](https://repository.oceanbestpractices.org/server9/api/core/bitstreams/42a763af-32c1-404e-bf08-5ba9d98f1047/content?isDownload=true) discusses reference comparisons between calibrations. It supplies no device-specific certificates here.
