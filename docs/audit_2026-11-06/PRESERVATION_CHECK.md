# Final preservation check — 2026-11-06

Checked at `2026-11-06T14:47:30.365582+00:00`. This was a read-only hash comparison, not a new scientific experiment. Only this report and `preservation_check.json` were created.

## Initial-state comparison

Initial inventory: **4,473 files**. Unchanged: **4,459**; changed: **14**; missing: **0**. Unexpected scientific-file changes or losses: **0**.

| Initial inventory category | Files | Unchanged | Changed | Missing |
|---|---:|---:|---:|---:|
| configs | 9 | 9 | 0 | 0 |
| data/processed except submission | 308 | 308 | 0 | 0 |
| data/processed/submission | 43 | 38 | 5 | 0 |
| data/raw | 3807 | 3807 | 0 | 0 |
| other scientific source | 37 | 37 | 0 | 0 |
| paper except submission | 167 | 167 | 0 | 0 |
| paper/submission | 61 | 54 | 7 | 0 |
| publication assembly source | 2 | 0 | 2 | 0 |
| src/data | 9 | 9 | 0 | 0 |
| src/models | 10 | 10 | 0 | 0 |
| tests | 20 | 20 | 0 | 0 |

Expected changes are confined to manuscript/derived submission outputs and the two publication-assembly modules explicitly listed below. This classification does not use an initial Git HEAD as a substitute for file identity; the inventory captures the actual initial working-tree hashes.

Changed/missing initial files:

- `src/evaluation/publication_report.py` — changed; expected publication revision.
- `src/publication_delivery.py` — changed; expected publication revision.
- `paper/submission/README.md` — changed; expected publication revision.
- `paper/submission/assembly_audit.json` — changed; expected publication revision.
- `paper/submission/checksums.json` — changed; expected publication revision.
- `paper/submission/manuscript_en.md` — changed; expected publication revision.
- `paper/submission/manuscript_en.template.md` — changed; expected publication revision.
- `paper/submission/supplement_en.md` — changed; expected publication revision.
- `paper/submission/supplement_en.template.md` — changed; expected publication revision.
- `data/processed/submission/checksums.json` — changed; expected publication revision.
- `data/processed/submission/manuscript_en.html` — changed; expected publication revision.
- `data/processed/submission/manuscript_en.md` — changed; expected publication revision.
- `data/processed/submission/supplement_en.html` — changed; expected publication revision.
- `data/processed/submission/supplement_en.md` — changed; expected publication revision.

Publication-assembly allowlist: `src/evaluation/publication_report.py`, `src/publication_delivery.py`; generated/source submission areas: `paper/submission/`, `data/processed/submission/`. All other inventoried source, configuration, test, raw-data and scientific-result paths were treated as protected.

## Final evidence manifests

| Manifest | Listed entries | Matching SHA-256 | Failures |
|---|---:|---:|---:|
| `docs/audit_2026-11-06/numerics/final_checksums.json` | 67 | 67 | 0 |
| `docs/audit_2026-11-06/provenance/checksums.json` | 36 | 36 | 0 |
| `docs/audit_2026-11-06/reproduction/checksums.json` | 49 | 49 | 0 |

Manifest formats were read as actually stored: numerics uses its `sha256` mapping; provenance uses nested `files[*].sha256` (with byte counts); reproduction uses a flat filename→SHA-256 mapping. Hash verification covers the listed entries; it does not validate scientific claims by itself.


## Coverage boundaries

There are **0 newly present files** inside the original inventory scopes. Their current hashes are recorded separately in the JSON; absence from the initial list means their before/after identity cannot be checked. The initial list did not cover the audit documentation itself or the temporary work environments. It also excluded `__pycache__` and `.matplotlib`. No claim is made that this initial snapshot covers every repository/workspace file.

The JSON retains every initial-file comparison, the precise changed or missing paths, newly present paths, manifest failures/unlisted paths, and the hashes of the inventories/manifests used. A later edit invalidates the corresponding time-specific match until checked again.

## Final assembly refresh

The preservation check was refreshed after the final publication assembly. Compared with the earlier check at `2026-11-06T14:45:14.434451+00:00`, **3 inventoried files** changed: `paper/submission/README.md`, `paper/submission/assembly_audit.json`, `paper/submission/checksums.json`. These are expected assembly-traceability outputs. All initial-state and evidence-manifest totals above remain unchanged. The manuscript and supplement source hashes remain unchanged from the earlier check. PDF deliverables outside the initial inventory are outside this before/after preservation claim.
