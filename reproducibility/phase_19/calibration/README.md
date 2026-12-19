# What two thermometers on one CTD can establish

## Data availability and instrument registry

The source register [sources.csv](sources.csv) contains direct immutable public URLs, SHA-256 of the original bytes, file sizes and UTC from the execution computer at retrieval. No dataset DOI was established. Cite the following sources as software-hosted samples and asset records, respectively.

1. Castelão, G. P. and seabird contributors. [Sea-Bird sample CTD files](https://github.com/castelao/seabird/tree/0e847017aed80bf8928cae447dd7f323b711e3fd/sampledata/CTD), PIRA001, dPIRX003 and dPIRX010. CNV headers identify NOc ANTARES, PIRATA BR-XIII and BR X. These are all dual ITS-90 temperature CNVs found in that sample directory. No primary archive match or chain of custody was established. Files may have been edited for software tests.
2. Ocean Observatories Initiative. [Asset management, CTDBPC](https://github.com/oceanobservatories/asset-management/tree/dc3de8c3ff1188de280ebbc523bb5ddef0036eab/calibration/CTDBPC), all seven dated CGINS-CTDBPC-06841 entries in this snapshot. This case was selected by directory order, independently of the Brazilian casts. Serial 16P64183-6841 is constant. The four CC_a coefficients vary from 2011 to 2024 (see coefficients.csv). Dates come from filenames. The files do not by themselves show as-found versus as-left response, reference uncertainty, maintenance history or the same transducer throughout. Coefficient changes cannot establish observed drift. No location, depth or concurrent observations assigned to these records.

|SBE 9 sample|Header date and position|Recorded support|Temperature SN and calibration field|
|---|---|---|---|
|PIRA001|24 Aug 2011, NMEA 07:55:20 UTC, 02°00.07′S 038°00.39′W|0.246–2.224 m, scans 11767–12048|5186, 22-Sep-09 and 5188, 24-Sep-09|
|dPIRX003|2 Apr 2008, 12°40.46′N 038°00.11′W|162–510 dbar|1721, 03/04/2007 and 2500, 06/01/2006|
|dPIRX010|17 Apr 2008, 04°06.34′N 038°00.80′W|1–1014 dbar|same as 003|

Retain literal slash dates given ambiguous date order. Pressure bins are not depths in metres. PIRA001 header reports 101,895 records but only 282 survive. The computer upload date says September, the NMEA and station dates say August, and manual longitude differs by 0.03′. We use scan order, never absolute clock alignment. Sensor type ID 55 occurs twice in PIRA001. No certified thermometer submodel or housing separation is assumed. Same CTD scan or bin implies common acquisition, with clock independence unsupported. Power, calibration standard sharing, pump delays, actual calibration uncertainty, nominal accuracy, drift bounds and assimilation histories are unverified for these casts. No external standard or post-deployment calibration was paired.

## Code availability

Run `python calibration/audit.py` from phase_19 using NumPy and public HTTPS. For local replay set CTD_CACHE to a folder with the ten registered basenames. Hashes are checked before analysis. Derived contrasts and summaries accompany this report. The [software licence](https://github.com/castelao/seabird/blob/0e847017aed80bf8928cae447dd7f323b711e3fd/LICENSE.rst) addresses code. Separate data redistribution rights for both sources remain unverified, so upstream files are retrieved from their hosts. Seek authoritative cruise archive versions, permission and discipline-specific deposition before publication. portal_checks.csv records reachability probes only, including failed URLs. A portal response neither establishes calibration coverage nor excludes records on another endpoint.

## Evidence and falsification

For each record D is 1000 times primary minus secondary temperature in °C. summary.csv reports all rows including invalid sentinels for failure auditing, then a screen requiring flag zero, both temperatures in [−2,40] °C and neither equal to the CNV sentinel, then an exploratory agreement screen requiring |D| ≤ 50 mK. The latter selects on the outcome. It cannot validate accuracy. Pearson correlations use only intact neighboring scans or pressure bins. SD divides by n.

* PIRA001 spans 281/24 seconds. The mean is −1.086 mK, SD 2.033 mK and adjacent r 0.958. First and second half means are −1.721 and −0.452 mK. Increment r is 0.463. Keeping every 24th scan gives r −0.401 on only 12 points. These variations in sensitivity.csv preclude a claim of enduring persistence. Motion through gradients, response mismatch and processing can all contribute. This is a short moving near-surface segment.
* Both older files used temperature filtering (0.030 s setting) and 1 dbar averaging with bad-scan exclusion disabled at binning. In 003 only 326 of 349 bins pass the first screen. In 010 all flags are zero despite primary 98.4519 °C and secondary 4.7091 °C at 1012 dbar. Even after range screening, the largest absolute difference is 34.477 °C. The mean switches from +53.85 to −5.30 mK under agreement selection. These data challenge a flag-only workflow. They do not diagnose a specific hardware failure. No pressure correlation is interpreted as temporal.

If Y_it = T_t + b_i + d_it + U_t + e_it then D/1000 contains b1−b2, differential drift and e1−e2, plus differential sampling error when water parcels differ. Adding arbitrary h_t to T and subtracting it from U leaves observations unchanged. Adding a constant to b_i and subtracting it from d_it also preserves them. Even if differential drift and sampling error vanish, observable noise covariance is K11 + K22 − K12 − K21. Any independent common process can be reassigned between ocean and shared error when both are unrestricted. Absolute bias, drift and individual noise covariance therefore require further restrictions. Neither the OOI coefficients nor the observed scan correlation specifies a correlation radius for a sequential test.

**中文核对**　已记录原文件地址、哈希、读取时间、异常和筛选敏感性。温度通道来自软件样例，尚无航次档案复核或独立标准器。OOI 校准参数属于另一台设备。不能将这些材料当作黄海部署验证、计量溯源证书或永久偏差的实证。
