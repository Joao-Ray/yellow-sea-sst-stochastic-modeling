# Source data and provenance

- noaa_oisst_ncss contains 17 original NOAA PSL OISST v2.1 annual native subsets. REGIONAL_INPUTS.json records exact provider URLs, byte sizes and SHA-256 hashes. Regional source tables give the unchanged cell support and daily weighted model loss.
- glorys_teos10_section.csv joins Phase 6A potential temperature and newly decoded salinity. GLORYS_SALINITY_INPUTS.json records raw versioned chunks, native coordinates and TEOS-10 metadata. The section was generated using EU Copernicus Marine Service information. [GLORYS12 DOI](https://doi.org/10.48670/moi-00021)
- physical_monthly_diagnostics.csv retains inherited ocean proxies and new calendar sensitivities. synthetic_network_geometry.csv is explicitly constructed and uses no ocean observations.
- SURVEY_METADATA.json preserves DataCite and the official file listing. The survey workbook was not accessible, so no field rows are present.
- rehearsal contains two genuine public NOAA final inputs, the staging manifest, independent timestamp queries and tokens, and public provider certificates. The earlier NOAA training shards are reproducible by their hashes and published source paths; archived prediction arrays were not backfilled. [NOAA OISST](https://doi.org/10.25921/RE9P-PT57)
