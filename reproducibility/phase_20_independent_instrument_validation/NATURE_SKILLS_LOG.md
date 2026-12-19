# Nature workflow provenance and execution log

Pinned upstream: Yuan1z0825/nature-skills, commit 53cecc0d65c9a0113bd34e00e1e0567c8c38f60e, plugin release 0.1.0 (manifest inspected). Phase 19 AGENTS.md and Phase 8 installer pin verified via repository API. The current executor did not expose the full installed skill tree; rather than falsely claiming installation, the exact pinned routers, manifests, selected references, and figure QA scripts were retrieved/verified via GitHub. Full installer was not run and full tree fingerprint is not certified in this environment.

| Workflow | Manifest | SKILL.md Git blob | Actual application / scope |
|---|---|---|---|
| nature-figure | 2.8.0 | 72a1c90240e74ec4b0690d61bba1d0b73ccbff22 | Python inherited from Phase 19; executed matching pinned alignment and collision scripts on six exports, visual review; 183 mm width; official Nature guide consulted, initial review, not final production compliance. |
| nature-reviewer | 1.5.0 | 04938b9c002d929365a84ddcedff577a39713178 | Independent role-specific simulated audits and post-review forensic synthesis; not identical blinded final packet; no real external review. |
| nature-academic-search | 2.0.0 | 9f0b745754a7370de70ae2c82d56ea89702b22ab | Pinned source routing and targeted DOI/title searches against publisher/arXiv/JMLR; dedicated MCP absent, web fallback; no exhaustive multi-database search. |
| nature-reader | 2.1.0 | cf8d3cbe6917d962fbb43de9218d4fad5c01e89f | Targeted source-grounded theorem excerpts and one abstract; no full bilingual paper reader produced; Fauß full text not verified in literature review. |
| nature-data | 2.2.0 | 5275750616e1b8f28be3ce260db5dc85bef33648 | Source inventory and availability distinction, SHA256 source check, missing-data/provenance gates; no durable publication DOI. |
| nature-citation | 2.1.0 | c0e85baf38357a1bd149e4fd3e2808d266c5bb6d | Citation provenance and claim matching; mathematical literature beyond Nature scope uses broader academic search; no CNS-only citation runner or complete RIS export claimed. |
| nature-writing | 1.5.0 | 15824495c1ff934b12c1f2ba65ccf4296f8a563a | Draft main/SI argument from actual proofs, retrospective categories and prospective limitations; no language-only contribution claimed. |
| nature-response | 1.7.0 | bbe80f90ea78f4d2550ee9b2ba6b75d4b66cf087 | Internal item-level triage with work status and concrete gaps, no actual journal decision or formal submission rebuttal. |

Exact selected reference blobs retrieved:

- nature-figure/static/core/contract.md: 22ad7508eb267f3abdfbfbd118bd72f0b1a48c66
- nature-figure/static/core/stance.md: a25771fa14da9fae77138334391098d37cd47ccd
- nature-figure/static/fragments/backend/python.md: 0f1647fd92f92215320ceb30d5a9a2eb25cc5281
- nature-figure/references/qa-contract.md: fb4c8d5942a5f3ccd979f4cc0a7f62f1b06759cb
- nature-figure/references/nature-article-requirements.md: 1d0e3508d6f43c987da74349aece07d2c98b3cae
- nature-data/static/core/workflow.md: ff2df21a06f4ff2f942cfddfc794002f4366dc37
- nature-data/static/core/stance.md: 1d2f42009a4df561731f493bed80f6a8bbbea7b2
- nature-data/references/nature-article-requirements.md: 863693ee0d4e788ef87601e1023a30007b1c7a25
- nature-writing/static/core/stance.md: 4d61effcfef8194b421756e7e21a4a2a7aa4fba5
- nature-writing/static/core/workflow.md: d050fab184a1be779a23e50dde6d6151188c5d15
- nature-reviewer/references/forensic-consistency-audit.md: 2aa8bcaa2da14298b31cdf9c045c524ec916e8a4
- nature-response/static/core/stance.md: a85e8800a0d063c50c0f55a4f5dd044074431013
- nature-response/static/core/workflow.md: 32271b3463409afdfab8361265616091642f92e0
- nature-response/references/qa-checklist.md: 45ebab7a29b1a63426780dc0d642f36915cb0ef8
- nature-academic-search/static/core/tools.md: 954ad9aee227624a1997deb801f1790feb4246aa
- nature-academic-search/static/core/routing-and-ops.md: 029bb390592f0299aa4a343237633260814bad40
- nature-academic-search/references/workflows/wf1-multi-source-search.md: f6583b3d0eddc13ebd07eed2b8d82bcbc67a58ad
- nature-academic-search/references/workflows/wf2-citation-verification.md: 4ee7681a55872cb1ea2f0a0221501ff2e2dd75da
- nature-reader/references/grounding-rules.md: 44ddd8d3d1af95765ed1d50a10d9f6c26f4f89ed
- nature-reader/static/core/principles.md: 1075068f23267e9f17e28ad306f40c5908169e59
- nature-citation/static/core/principles.md: bdc2d14a820d5937a635c6aa509947c9682a2e72
- nature-citation/static/core/workflow.md: ff10c408c957d2d66e7779bdf221b6e4251877d6
- nature-reviewer/references/editorial criteria and processes.md: 211f1d455069e74502412d1a386e675641327a39
- nature-reviewer/references/source-basis.md: 1b44dcb64e99501d53bf9b2d49fe94f2abd385e5
- nature-reviewer/references/qa-checklist.md: 6ed341c857b13ea6481302c6904b31d892f7129d
- nature-shared/core/main-text-discipline.md: ec34c0648aedf42c7c18b5445ea4af6b5208aeb2
- nature-shared/core/nature-abstract.md: 19dbbd69703c7c898734c295782875b90637d4a5

Pinned QA script Git objects verified against local bytes (not merely named):
- audit_panel_alignment.py: ccceac328fce90e4346751e31615f5b0b6e24fca.
- audit_figure_collisions.py: 4de09fe12fafc0773b8bf9eb172a6aa8ea59d218.
- Both ran for Fig1–6; alignment JSON/overlay and rendered PDF collision log retained. The scripts are from the Apache-2.0 upstream; license retained.

Nature official source verified: https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/ (183 mm double column, 89 mm single column; initial-review legibility, vector artwork). Current output uses 183 mm wide single-panel PDF/SVG, 300 dpi PNG, and 7 pt base type. Final production compliance remains subject to actual editor requirements.

Review scope: Nature flagship; manuscript/research with a conditional methods result, English; pointwise internal response, not a real decision package. Citation DOI/title verification focused on the named prior work; exact links and theorem-level limits in ORIGINALITY_AUDIT.md. No physical data inferred from a skill.

