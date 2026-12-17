# Phase 8 · Nature Skills and scientific production

[Installation inventory](INSTALL_MANIFEST.json) · [Codex discovery](CODEX_DISCOVERY.json) · [Python lock](requirements.lock) · [Usage record](USAGE_RECORD.md)

[Revised paper](MANUSCRIPT.pdf) · [Companion figure atlas](COMPANION_FIGURE_ATLAS.pdf) · [Individual figure files](figures/) · [Figure audit](FIGURE_AUDIT.csv) · [Review and forensic synthesis](review/SYNTHESIS.md) · [Data availability](DATA_AVAILABILITY.md) · [Verified references](citations/CLAIM_SUPPORT.md)

## Verified installation

Upstream default branch `main` pointed to `53cecc0d65c9a0113bd34e00e1e0567c8c38f60e` when checked on 17 December 2026. The tags query was empty and the latest-release API returned 404. Its plugin manifest declares version 0.1.0. The `nature-figure` and `nature-shared` manifests report 2.8.0 and 1.6.0. Per-skill versions and tree hashes appear in the inventory, with null for versions the skill does not declare. [Pinned upstream](https://github.com/Yuan1z0825/nature-skills/tree/53cecc0d65c9a0113bd34e00e1e0567c8c38f60e)

The project installed 25 directories and 840 files under `.agents/skills/`, retaining references, scripts, assets, manifests, static material and shared resources. The official upstream `--check` verified all 25. Its default home target is replaced by the repository's project-scope path. The installer detects same-name differences before writing, compares each file and its executable flag, and leaves separately installed user skills untouched. Codex CLI 0.172.0-alpha.2 returned 25 enabled entries with repository scope, including the support entry `nature-shared`. The upstream skill index counts 24 task skills, and the frontmatter alias `researchwrite` comes from directory `nature-proposal-writer`.

The isolated Python 3.12.14 environment resolved 96 locked packages. Matplotlib 3.11.2, Cartopy 0.26.0, Xarray 2026.12.0, SciPy 1.18.1, cmocean 4.0.3 and related projection, NetCDF, TEOS-10 and QA dependencies passed compatibility and runtime checks using actual NOAA inputs. Optional Playwright Chromium 160.0.8195.19 also passed a local launch test. Service-backed options require their corresponding authorized credentials. Configuration examples do not provision live patent, literature-provider or image-generation accounts.

## Reproduce in a fresh project Cloud checkout

The repository pins and bootstraps the full source rather than making Cloud snapshots responsible for scientific reproduction. From the repository root:

~~~bash
D=reproducibility/phase_08_nature_skills
bash "$D/bootstrap.sh"
python "$D/scripts/install_skills.py" --check
python "$D/scripts/verify_discovery.py"
~~~

Use the normal Codex app-server process to query discovery. A read-only nested Cloud tool sandbox can restrict the CLI's initialization files, requiring access for that verification command. The project installer itself writes only inside the checkout. When using the skill's preference reader, set `NATURE_FIGURE_CONFIG` to `$PWD/.nature-runtime/nature-figure.json`.

For editorial builds, supply an authorized installation of Arial (normal and bold), Pandoc, and XeLaTeX with Liberation Serif and Latin Modern Math. The Scientific Python lock installs independently of system fonts and office tooling.

~~~bash
D=reproducibility/phase_08_nature_skills
V=.nature-runtime/venv/bin/python
MPLBACKEND=Agg MPLCONFIGDIR="$PWD/.nature-runtime/mpl" \
    "$V" "$D/scripts/redraw.py" --font-dir /path/to/arial
"$V" "$D/scripts/check_figures.py"
"$V" "$D/scripts/build_pdfs.py" --scratch "$PWD/.nature-runtime/papers"
"$V" "$D/scripts/forensic_checks.py"
~~~

To reproduce line-by-line source checks, use the full repository checkout. The generated files live in Phase 8, and figures read the existing Phase 6A and Phase 7 data and result tables without scientific changes.

## Figure and manuscript verification

The revised paper uses five current Phase 7 evidence plates. The other six mains and six Extended Data plates are assembled in a separate companion atlas for the inherited evidence. All 17 were rendered and visually inspected at 183 mm, exported as editable PDF and SVG and 500 dpi PNG. The baseline collision scan flagged seven plates for required fixes and one for review. All 17 revised PDFs pass collision and 1.5-pt alignment gates and their effective Arial labels are 5.4–6.0 pt minimum, with bold 8 pt panel markers. Rasterization is limited to previously sampled fields and map reference layers where appropriate. No SST values, native geographic sampling, intervals or test decisions were altered.

The editorial pass revised the abstract and evidence sequence, presented the network difference as a same-layout comparison, clarified retrospective evaluation and separately recorded a machine-readable unsigned view of the signed staging bytes. Neither the physical cause of the ocean association nor an independent shelf ranking is established. No operational cohort was launched. [Authorial changes and research limits](review/SYNTHESIS.md)
