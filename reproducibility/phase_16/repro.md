# Simulated review · Reproducibility

Interim snapshot only. The Phase 15 integer run and refined bound have separate outputs. The Phase 14 replay in run.log stopped at a missing Phase 7 GLORYS section. Preserve this failure and label any isolated algebra checks separately from end-to-end replication.

At inspection, refine.py printed results without testing the risk ceilings. Add assertions on integer outputs, record the maximizing grid cell, reconcile the executable decision threshold with the recursion, and retain a clean-environment rerun with dependency versions and hashes. Link each raw profile used to its QC mask and source file. The presence of rawargo.csv alone cannot establish independent validation. I inspected code and logs only.
