# Reproduction audit entry points

All commands below are executed from the repository root in a disposable checkout. Never overwrite original frozen archives to make a reproduction pass. Do not use `--install-exact` unless byte identities have been independently checked. The current working tree has changes beyond local Git HEAD; `environment.json` records executed source hashes and configurations.

## This audit

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c docs/audit_2026-11-06/reproduction/environment_constraints.txt
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export MPLCONFIGDIR=/tmp/yellow-sea-audit-mpl
export PYTHONPATH=.
.venv/bin/python docs/audit_2026-11-06/reproduction/run_audit.py
.venv/bin/python docs/audit_2026-11-06/reproduction/check_research_storage_precision.py
.venv/bin/python docs/audit_2026-11-06/reproduction/run_flow_checks.py
.venv/bin/python -m src.confirmation_rebuild --output-dir /tmp/yellow-sea-confirmation-new
.venv/bin/python -m pytest -q
```

`run_audit.py` requires the archived processed inputs, forecast CSVs and fitted model files. These are scientific audit materials, not guaranteed to be shipped by a fresh Git checkout. Load only trusted joblib files whose checksums have been verified. `run_flow_checks.py` also requires the original cached OISST subsets and fixed boundary files; it verifies hashes without downloading or rewriting them. See `input_hashes.json`, `raw_sst_hashes.json`, and the parent evidence inventory. Model timestamps and predictive tolerances are fixed in `protocol.json`.

Raw NetCDF-to-regional-mean verification covers both evaluated regions. Stored-model replay is distinguished from fixed-parameter refitting, full model selection, and full acquisition-to-score reproduction. The matrix does not grant a stronger status based on an equal annual RMSE. Missing phases remain missing.

## Existing full scientific pipeline (not all rerun in this audit)

These are the repository entry points and dependencies, not a statement that each stage succeeded during this audit:

1. `python -m src.research`: acquire NOAA PSL OISST subsets and Marine Regions boundary; build the 2010–2025 fixed-domain daily series; train/select/calibrate folds; predict, score and render the original research results.
2. `python -m src.validation evaluate`: use the existing frozen temporal protocol, acquire 2026 extension, reconstruct frozen regional forecasts and score the holdout.
3. `python -m src.independent`: acquire/match 2026 RSS AMSR2 with the frozen forecast and scoring protocol.
4. `python -m src.publication`: fit training-only EOF controls, select on 2020–2021 and produce spatial/seasonal diagnostics.
5. `python -m src.confirmation_rebuild --output-dir <new-empty-folder>`: rebuild the locked 2023–2026 seven-model source-grid forecast cube and retain every byte/numerical difference. Production confirmation scoring expects archives at `data/processed/confirmation`; do not replace them after a mismatch.
6. `python -m src.confirmation acquire --workers 4`, then `python -m src.confirmation_evaluation`: acquire AMSR2 2023–2025 and score the locked source cube.
7. `python -m src.insitu acquire --workers 3`, then `python -m src.insitu evaluate`: acquire iQuam, perform QC/matching, and generate the descriptive buoy scores. A different download channel does not establish independence.
8. `python -m src.process_transfer prepare`, `acquire --workers 3`, `evaluate`; then `python -m src.process_external` and `python -m src.process_alignment`: source/destination SST and reanalysis; original raw-transfer ablations and controls.
9. `python -m src.anomaly_transfer prepare`, `evaluate`, `external`, `deliver`; `python -m src.anomaly_benchmarks`; `python -m src.anomaly_reference_external`: expanded anomaly-transfer variants and decay controls. Check each module's `--help` because several modules use subcommands and protect an existing design.
10. `python -m src.destination_validation prepare`, `evaluate`, `deliver`: existing pre-scoring-locked destination analysis; its frozen upstream files and protocols must be supplied; it reuses the existing rectangular satellite/iQuam caches and has no acquire subcommand. Commands are subject to existing-file guards.
11. `python -m src.buoy_robustness`, then `python -m src.publication_delivery`: retrospective platform support analysis and manuscript/figure assembly.

The pipeline contains intentional guards and relative input paths. An empty checkout is insufficient until the documented raw data, archived source versions and processed phase dependencies have been acquired or reconstructed. Download success is not a redistribution license. Use the sibling provenance/permissions report to obtain provider data lawfully. No credentials or unapproved raw data are included in this audit directory.

## Environment and resources

Current empirical calculations run on Python 3.11.16 with exact direct dependency pins in `requirements.txt` and the additionally recorded transitive constraints in `environment_constraints.txt`. A new environment with exactly the same installed package versions was successfully created from those requirements/constraints. This is same-platform reproducibility, not a cross-platform numerical test. Tree-native `n_jobs=2` is retained; BLAS threads are restricted for audit comparability, not claimed to cure sensitivity. `environment.json` records actual versions and code hashes. A separate clean environment installation and isolated-source test logs are retained; inspect their final exit results before interpreting success. Raw inputs occupy roughly 0.2 GB, processed archives roughly 0.6 GB, and duplicated environments/caches can require more than 1 GB. This is a local footprint estimate, not a peak memory or cloud-cost benchmark.

Repository `LICENSE` is MIT for the software/documentation. It does not confer rights over NOAA, RSS, Marine Regions or original-provider data, nor resolve authorship of the paper. External rights are evaluated separately.

## Explicit isolated real-data check

The executed clean check used a separate directory containing only copied `src/`, `tests/`, `configs/`, license/requirements, a newly installed environment, and two declared inputs under `audit_inputs/`: the source daily CSV copied as `source_daily.csv`, and rows from the original research predictions with `domain == iho_yellow_sea` and `fold == 2023-2025` written as `expected.csv`. Run `clean_empirical_check.py` from that isolated directory. Both fixture hashes and every copied source hash are in `clean_environment.json`. The check produces 48 calibration/test × lead × model comparisons in `clean_empirical_results.csv`. The separate synthetic `src.demo` uses generated data and is only a software smoke check; it is not empirical replication.
