# Phase 20 | resource and power plan

No quotations or invoices were available. All monetary totals, expected cost per correct decision, worst-case deployment price and realized savings are **unpriced**. Simulated budget units have no currency conversion. No costs were inferred from assumed retail prices.

## Quote request worksheet

Request an itemized currency, quantity, unit price, validity date, lead time, taxes, shipping, supplier ID, signed quote URI and maximum cancellation liability per row. Use one currency per scenario or archive dated conversion evidence. Quantities are planning allowances only.

| Resource | Quantity or pricing basis | Quote / currency / evidence |
|---|---|---|
| Procurement or rental | Two rotating probes, two independent reference assemblies, four readouts, UTC checks, mounts, bath and controller | Pending |
| Calibration | Four incoming and four outgoing checks with separate R1 and R2 chains, response and covariance reports | Pending |
| Bench | Five reset days plus commissioning, one technician and one blind custodian, hours by time sheet | Pending |
| Deployment and recovery | One mobilization and recovery per field site if separately approved | Pending |
| Vessel | Standby, transit, working and weather days per sailing, quoted daily caps | Pending |
| Maintenance | Inspection, fouling control, spares, recertification and logistics | Pending |
| Processing | QC, time alignment, audit, analysis, storage, archiving, personnel hours | Pending |
| Failure | Lost sensor, failed launch, recovery, cancellation, idle staff, downtime and insurance excess | Pending |

The bench needs no vessel. Keep separate incremental field and bench ledgers. For a single project report both full cash expenditure and allocated instrument-use costs with lifetimes. Do not add purchase and rental for the same assembly.

Let F be nonoverlapping fixed costs. Attempt j is reached with probability p_j, costs c_j conditional on reach and incurs additional loss l_j with conditional failure probability d_j. For deterministic line items expected total is F + sum_j p_j(c_j + d_j l_j). For variable costs use conditional means for each component. Include abstentions, failed and stopped attempts. Under hard limits of N attempts and capped liabilities the conservative upper cost is F_max + sum through N of (c_max,j + l_max,j). Absent enforceable weather, recovery and liability caps a finite worst case is unsubstantiated. Divide expected total by expected correct decisions across replicated campaigns for a long-run unit cost if the denominator is positive. A path with no correct decision has no finite cost per correct decision. Compare policies at matched risk and power, separately reporting abstention and failure.

## Sensitivity calculations for a fresh study

For a one-sided paired normal mean test with known independent block SD σ and target mean reduction Δ = 0.02 °C, N = ceil[((1.644854 + 0.841621)σ/Δ)²]. This is planning arithmetic under specified assumptions. It uses no pilot estimates.

| Assumed σ (°C) | Complete blocks | Attempts by expected yield at 80% completion |
|---:|---:|---:|
| 0.02 | 7 | 9 |
| 0.04 | 25 | 32 |
| 0.08 | 99 | 124 |

Expected yield is not a completion guarantee. If the design requires 95% probability of attaining N independent successes under a justified constant success probability p, find the smallest m with Pr[Binomial(m,p) ≥ N] ≥ 0.95. Before acquisition replace known-SD calculations with an externally justified upper variance and a noncentral t design for estimated SD, allowing for clustering, incomplete pairs and sensitivity to shared standards. Five feasibility blocks cannot reliably estimate tail variance.

The separate 5% decision-risk target would require at least 59 independent trials with zero errors for a single one-sided 95% exact upper bound below 5%, since 1 − 0.05^(1/59) ≈ 0.0495. This calculation does not establish 80% correct-decision power or simultaneous control across classes. Predefine class denominators and simultaneous error allocation for formal evaluation.
