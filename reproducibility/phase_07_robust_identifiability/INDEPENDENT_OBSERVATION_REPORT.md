# Independent reference investigation

## April 2023 Blue Ocean 101

DataCite and the provider file-list endpoint returned HTTP 200. The citable record lists R/V Blue Ocean 101, 12–28 April 2023, 46 stations, and surface/bottom temperature and salinity. It lists CC BY 4.0. The dataset contains other chemistry observations; Phase 7 sought only physical observations and matching metadata.

The public file listing advertises `data.xlsx`, 236,960 bytes, with provider SHA-256 `8c24666cd3a2b49a84013f07dfbc266447fea0198b605ed52e2d4abf2f2011cb`. The listed file endpoint returned HTTP 403 and an HTML response. The listed hash refers to the workbook and was never attributed to the denial response. No station rows, UTCs, depths, calibrations or quality flags were verified. The official application path is to use the DOI repository page and its author-contact information, or ask Mendeley Data support for access to the advertised file. The lawful author route for missing metadata is the dataset creators Zhibo Wang and Xuegang Li at the Institute of Oceanology, Chinese Academy of Sciences. No contacting was necessary to document this access outcome. [Dataset DOI](https://doi.org/10.17632/nnr7xnfybc.1)

Even if all 46 station rows are available, one identified cruise does not meet the frozen 3-platform/30-date test gate. It could still audit depth, timing and representativeness in April 2023. Eligibility as an independent reference needs documented version-specific absence from OISST calibration/assimilation, AMSR2 processing and wherever relevant the comparison products. [Frozen anchor split](configs/PROTOCOL.json)

## Other public paths

| Source | Current evidence | Remaining gate |
| --- | --- | --- |
| KMA | Public marine API listing reachable. API service information reproduced by the access probe. | Request authorized station data and servicing metadata through the portal, plus GTS ingestion history. |
| KHOA | Public API catalog reachable. No authenticated station-series request performed. | Use the portal’s official key request and obtain original instrument depth, UTC and calibration history. |
| ICOADS | Public source landing reachable. Some constituent SST observations may be input to gridded analyses. | Trace each candidate platform and time against the exact analysis ingestion history. |
| Argo | GDAC reachable; Phase 6A verified 24 archive files and 17 geographical positions. | Depth/near-surface profile availability does not document non-ingestion. Use positions as context. |
| iQuam | Public source landing reachable; released holdout table remains verifiable. | iQuam applies quality control, not an independence certificate; collocated versions overlap. |
| Copernicus Marine In Situ | Public temperature/salinity product description reachable. | Platform and provider metadata, including matching verification-product ingestion logs, before any primary score. |

[Probe receipts](logs/data_access.json) · [Provider metadata](source_data/SURVEY_METADATA.json)
