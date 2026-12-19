# Phase 26 · Bohai and Yellow Sea SST

[English manuscript](Phase26_JOUC.pdf) · [Editable draft](Phase26_JOUC.docx) · [Figure PDFs](figures/) · [Primary scores](analysis/increment.csv) · [Block sensitivity](analysis/uncertainty.csv)

This directory extends Phase 25 (91ebc77) from the Phase 23 lineage. Phase 24 reported a positive seven-day memory–skill association in 9/10 years in each northern region and 5/10 shelf-wide. Phase 25 reconstructs the annual fields and asks whether knowing memory lowers the error of a future skill map. The validation decade had already been examined. Treat this as a retrospective analysis.

|Domain|Gain over historical skill at 7 d|Joint 95% resampling range|Years improved|
|---|---:|---:|---:|
|Bohai|−5.90%|−11.85 to 2.23%|1/10|
|Northern Yellow Sea|1.75%|−0.76 to 4.21%|8/10|
|Southern Yellow Sea|−0.004%|−0.012 to 0.003%|5/10|
|All cells|−0.17%|−2.56 to 2.37%|4/10|

Positive means lower RMSE of centered annual spatial ranks. H denotes historical skill, L denotes same-lead training autocorrelation, M denotes first 1/e crossing. Compare H with HM, L with LM and HL with HLM. The northern Yellow Sea estimate falls to −0.12% for HL versus HLM. Depth matching is observational. The original four snapshot dates give 14 shared cell–dates. Phase 26 revisits all 123 daily files in the same four months. See the following checks.

## What changed

- Figure 3 separates within-region and between-region contributions using basin ranks. The between-region term reversed the sign in 2021 and 2023. The sum of within-region terms was already negative in 2018, 2020 and 2022. See analysis/decomposition.csv.
- Figure 7 adds six estimation windows. The rolling five-year northern gain is −0.63%. In analysis/robustness.csv the omit rows exclude just one year from the regression, not from historical predictor construction. In error_components.csv, alignment minus cost is the reduction in MSE. diagnostic_scale uses evaluation outcomes and must never be used to fit the forecasts.
- Figure 8 compares daily paired means, single closest-in-time pairs and the spatial ordering of satellite skill. The original common.csv remains for the frozen replication check. The new shared.csv contains two rows per cell–date. Analysis files matched_errors.csv, matched_omission.csv, nearest_time.csv and time_checks.csv describe time and weighting sensitivity. In sampled_rank.csv, obs denotes observed anomalies, grid uses identical sampling dates and target is the full-year OISST ranking on the same cells. Missing correlations indicate fewer than ten eligible cells. The sample does not validate the full decade.
- All analyses are retrospective. The four months were chosen in the earlier work. Do not interpret the number of cell–dates as an independent sample size.

## Reproduction

Run from this directory with Python 3.11+, curl and the packages below. Keep a copy of published outputs for comparison. The replication ZIP includes source/daily.npz and analysis/fields.npz. To rerun just the new external statistics from pass_means.csv.gz and nearest_time.csv, run python source/verify.py. Git users should download SST first. The external raw rematch is optional for redrawing the figures from the provided derived tables.

```bash
python -m pip install numpy pandas scipy netCDF4 h5py matplotlib pillow python-docx pymupdf
mkdir -p QA
export OPENBLAS_NUM_THREADS=1
# Skip next command for the full replication ZIP
python source/get_sst.py ../oisst26
python source/rebuild.py
python source/test25.py
python source/external.py
python source/robust.py
python source/verify.py
# Optional, use an empty directory and allow at least 5 GB for raw files
mkdir -p ../observations26
python source/get_external.py ../observations26
python source/collect.py ../observations26
python source/rematch.py ../observations26
python source/verify.py
# Compare analysis/all_hash.csv with the archived values before use
python source/plots.py
python build.py
# Requires LibreOffice and Times New Roman or a metrically compatible font
soffice -env:UserInstallation=file:///tmp/phase26office --headless --convert-to pdf --outdir ../layout26 ../Phase26_JOUC.docx
python vector.py ../layout26/Phase26_JOUC.pdf
```

The document scripts write to the parent directory. Check pagination after font changes. Figure exports include 158 mm PDFs with vector text, SVG, and 1000 dpi PNG and TIFF. The panel alignment utility comes from [nature-skills](https://github.com/Yuan1z0825/nature-skills/tree/53cecc0d65c9a0113bd34e00e1e0567c8c38f60e).

## Data provenance and checks

- NOAA PSL URLs and the original mask are in source/DATA_MANIFEST.csv. NetCDF container hashes may change between requests. source/download.csv records this extraction and little-endian float32 hashes of the 651 cells sorted by latitude then longitude. The downloader checks all 44 annual arrays.
- source/results/link_grid.csv fixes original cell membership, depth and audit fields. source/etopo_shelf.npz supplies ETOPO1 nodes. source/sors.csv holds station aggregates. source/results/external_daily.csv supplies archived daily error summaries. These are inputs, not fully rederived from raw sensor records.
- The two external manifests describe satellite and in situ inputs. Reprocessing uses four monthly iQuam files and 123 daily AMSR2 files in 2024. See coverage.csv for daily URLs and all_hash.csv for all 127 hashes. Save a copy of the supplied hashes before reproducing. analysis/shared.csv holds two rows per shared cell and day. See coverage_checks.csv for alternative weighting and minimum sampling thresholds. Station daily values and predictions are in analysis/station.csv.
- Inspect analysis/audit.csv, annual_scores.csv, predictions7.csv, coefficients.csv, matched_pairs.csv, confounding.csv and delete_block.csv alongside the summary metrics. The paper reports annual medians for association and pooled RMSE for gains.

## 投稿前核对

作者顺序、英文单位和邮编、通讯作者邮箱与电话、基金和利益冲突暂未填写。提交前由作者核实署名、数据许可、生成式 AI 使用声明和参考文献，确认期刊最新模板及图件要求。若要主张七天技巧排名获得独立验证，还需跨季节、多年重复的同格观测。当前稿件未作这一主张。

## 结果解读

共同样本覆盖 120 天、13 个格点。459 对中有 448 对来自 5 个格点，另外 8 个格点各只有 1 至 2 天。按格点日期等权时 AP 误差较低，按全部格点等权时 EOF–AR 误差较低。渤海没有共同格点。单独用卫星数据检验时，312 个格点符合门槛，渤海只有 17 个。海温记忆对全海域七天排名的帮助缺乏稳定证据。本文没有把不同数据产品当作完全独立的观测。
