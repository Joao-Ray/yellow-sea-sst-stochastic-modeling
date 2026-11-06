# SLSTR-only validation candidate: bounded source follow-up

Checked 2026-11-06. This is a document audit; no candidate observations were downloaded or scored. It does not establish an independent validation subset.

**Decision:** retain SLSTR-only L3C as a promising additional observation source, but do not label its 2023–2025 values completely independent of all in-situ/analysis inputs. Retrieval calibration, cloud screening, depth adjustment and record-level provenance are distinct questions.

## Verified sources and findings

| Question | Current evidence | Locator and boundary |
|---|---|---|
| Exact product and permissions | CEDA identifies v3.0 SLSTR-only daily 0.05° L3C, with separate day/night files, skin and adjusted 20-cm estimates. The record specifies CC BY 4.0 and public access. Data after 2021 are ICDR extensions, not the historical CDR. | [CEDA catalogue](https://catalogue.ceda.ac.uk/uuid/a104ed92bddd4c56b11127d4cc49b8d4/), Abstract and access rules. Catalogue availability is not confirmation of complete Yellow Sea coverage. |
| Direct buoy-calibrated retrieval? | The original paper distinguishes NOAA AVHRR harmonisation against in-situ observations from dual-view SLSTR. SLSTR acts as a satellite reference with physically generated retrieval coefficients; its retrieval-stage independence has explicit methodological support. | [Embury et al. 2024 full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10980736/), “Radiance harmonisation” paragraphs 2–6; “Retrieval of skin SST (dual-view sensors)”, coefficient equation and following paragraph. This supports a calibration-stage distinction, not an audit of every ICDR input record. |
| OISST/background/cloud dependence? | The SST prior switches from CCI v2.1 to ERA5-provided **OSTIA** in January 2022. Cloud screening depends on that prior. The table does not specify OISST. | [ATBD v3.1](https://climate.esa.int/documents/2367/SST_CCI_D2.1_ATBD_v3.1-signed.pdf), §3.4, printed p.14 / PDF p.17, Table 7; §4.1–4.2, printed pp.17–18, Eqs.1–3. Absence from the table does not prove every indirect dependency absent. |
| Skin versus adjusted depth | The adjusted estimate uses NWP-driven skin/warm-layer models, not a direct 20-cm observation. | [ATBD](https://climate.esa.int/documents/2367/SST_CCI_D2.1_ATBD_v3.1-signed.pdf), §4.4, printed pp.21–23 / PDF pp.24–26, Eq.11: observed SST plus skin, depth and time corrections. PDF pages 25–26 were visually inspected. |
| Quality screening | Infrared quality flags incorporate cloud probability and other retrieval checks. SLSTR uses ERA5 ancillary fields; the guide distinguishes its skin and 0.2-m products. | [Product User Guide v1.1](https://climate.esa.int/documents/2568/SST_CCI_D4.2_PUG_v1.1.pdf), §3.6.6.1 printed p.30; §5.3 printed pp.38–39. Its “largely independent” description must be interpreted alongside the documented prior pathway. |
| Could that prior carry buoy information? | Operational OSTIA combines satellite measurements with ship, drifting-buoy and moored-buoy observations. | [NASA PO.DAAC OSTIA description](https://podaac.jpl.nasa.gov/dataset/ostia-ukmo-l4-glob-v2.0), dataset description. This establishes a possible indirect pathway through the stated prior; it does **not** establish inclusion of any study platform or quantify dependence. |

The paper's “Gridded SST products” subsection describes daily L3C selection from individual-sensor L3U retrievals. It is not the blended, gap-filled L4 product. Consequently, restrictions or in-situ adjustments applying to the historical multi-sensor L4 record should not simply be attributed to SLSTR L3C. [Original methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC10980736/).

## What can and cannot be concluded

**Confirmed within a defined scope:** the published dual-view SLSTR retrieval uses physics-derived coefficients, and the proposed L3C is a single-sensor product. **Evidence insufficient:** complete record-level independence from the project's buoys/OISST errors, particularly for 2023 onward when the documented background is OSTIA. This potential pathway was not quantified per pixel.

Skin and adjusted SST answer different comparison questions. Neither choice establishes independence; prespecify and report them separately if acquired.

Before any new scoring: identify exact ICDR production version and actual ancillary provenance; obtain the relevant 2023–2025 file metadata; audit overlap, quality/support and missingness on the fixed regional masks; freeze the comparison and uncertainty plan; then acquire and score without choosing the source or representation by resulting model advantage. For the present paper, this remains a documented candidate, not completed external validation.

## Access and unresolved documentation

The Nature publisher page redirected to an inaccessible authentication endpoint; the same original article's complete PMC text was read instead. Official ATBD and PUG text were accessible; one attempted screenshot of PUG PDF p.41 timed out, so its corresponding text passage was used. The PUG reports roughly two-week ICDR delay while the catalogue describes one-month updates; actual delivery latency for individual candidate files was not verified. No paywall purchase, provider contact, full source-code audit, individual-file lineage check, or new observation acquisition was performed.
