# Prospective readiness and verified 2026 rehearsal

The Phase 3 protocol SHA-256 remains 73fe1dc6ea1f8d91f6e5dfc76088d9e74d204147868c55d3f8312dd166e424cb. The model source at 99aaaec4fee5c34b41f60ef784875830dbf44a1a was checked out detached. Both original 651-coordinate hashes and training-data SHA 04a0871e4302829ec3a03950241eec7f11fe501ab7dafab829fb9b71a4729d0e were recovered from native NOAA archives. An initial extraction correctly rejected two missing grid centres; the clean stage reacquired the exact envelope.

1. Parsed genuine archived final NOAA input for 2025-12-31 at 651 cells. The FreeTSA RFC 3161 receipt was independently checked against both its query and actual bytes.
2. Rebuilt state through the historic 2026-11-28 cutoff and verified that its closing row equals the separately named final NOAA file at all 651 cells.
3. Ran the pinned model under NumPy 2.1.3 and scikit-learn 1.7.2. Both 651-cell arrays were finite. The staging-only archive was written and verified in memory; the published manifest contains output hashes, with the actual 2026 staging UTC.
4. Obtained a separate signature over that staging manifest digest. OpenSSL verified request, content and certificate chain. The signed time was 2026-12-17 07:36:33.581 UTC. Tampering was rejected.
5. Checked UTC window boundary fixtures and missing-input rejection. A separate point-in-time probe of the precise 2026-12-01 NOAA final URL returned HTTP 404. This is a preflight result, not an issue or a measurement of eventual first-release time.

The old issue program still uses a nonempty local release-evidence field. The production wrapper needs contemporaneous authentication of NOAA availability, public forecast receipts validated against the intended digest, a first-available RSS ledger, and independently reconciled start of the 1,095-day clock. The TSA record certifies when the staging manifest existed. No live issue was called, no system time was changed, and no historical forecast was backfilled. A 2027 cohort remains inactive.

[Staging manifest](source_data/rehearsal/STAGE_MANIFEST.json) · [Operational rehearsal](logs/prospective_rehearsal.txt) · [Signature and tamper checks](logs/prospective_timestamp.txt) · [Original protocol](../phase_03_empirical/PROSPECTIVE_PROTOCOL.json)
