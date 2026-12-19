# Phase 25 · Bohai and Yellow Sea SST

[English manuscript](Phase25_JOUC.pdf) · [Editable draft](Phase25_JOUC.docx) · [Figure PDFs](figures/) · [Primary scores](analysis/increment.csv) · [Block sensitivity](analysis/uncertainty.csv)

This directory builds on Phase 23 (928d8c9). Phase 24 reported a positive seven-day memory–skill association in 9/10 years in each northern region and 5/10 shelf-wide. Phase 25 reconstructs the annual fields and asks whether knowing memory lowers the error of a future skill map. The validation decade had already been examined. Treat this as a retrospective analysis.

|Domain|Gain over historical skill at 7 d|Joint 95% resampling range|Years improved|
|---|---:|---:|---:|
|Bohai|−5.90%|−11.85 to 2.23%|1/10|
|Northern Yellow Sea|1.75%|−0.76 to 4.21%|8/10|
|Southern Yellow Sea|−0.004%|−0.012 to 0.003%|5/10|
|All cells|−0.17%|−2.56 to 2.37%|4/10|

Positive means lower RMSE of centered annual spatial ranks. H denotes historical skill, L denotes same-lead training autocorrelation, M denotes first 1/e crossing. Compare H with HM, L with LM and HL with HLM. The northern Yellow Sea estimate falls to −0.12% for HL versus HLM. Depth matching is observational. Only 14 shared cell–dates contribute to the common satellite and in situ check. Temperature RMSE checks do not validate spatial ranks independently.

## Reproduction

Run from this directory with Python 3.11+, curl and the packages below. Keep a copy of published outputs for comparison. The replication ZIP includes source/daily.npz and analysis/fields.npz. Git users should download SST first. The external raw rematch is optional for redrawing the figures from the provided common.csv.

```bash
python -m pip install numpy pandas scipy netCDF4 h5py matplotlib pillow python-docx pymupdf
mkdir -p QA
export OPENBLAS_NUM_THREADS=1
# Skip next command for the full replication ZIP
python source/get_sst.py ../oisst25
python source/rebuild.py
python source/test25.py
python source/external.py
# Optional, use an empty directory and allow over 1 GB for raw files
mkdir -p ../observations25
python source/get_external.py ../observations25
python source/external.py ../observations25
# Compare analysis/external_hash.csv with the archived values before use
python source/plots.py
python build.py
# Requires LibreOffice and Times New Roman or a metrically compatible font
soffice -env:UserInstallation=file:///tmp/phase25office --headless --convert-to pdf --outdir ../layout25 ../Phase25_JOUC.docx
python vector.py ../layout25/Phase25_JOUC.pdf
```

The document scripts write to the parent directory. Check pagination after font changes. Figure exports include 158 mm PDFs with vector text, SVG, and 1000 dpi PNG and TIFF. The panel alignment utility comes from [nature-skills](https://github.com/Yuan1z0825/nature-skills/tree/53cecc0d65c9a0113bd34e00e1e0567c8c38f60e).

## Data provenance and checks

- NOAA PSL URLs and the original mask are in source/DATA_MANIFEST.csv. NetCDF container hashes may change between requests. source/download.csv records this extraction and little-endian float32 hashes of the 651 cells sorted by latitude then longitude. The downloader checks all 44 annual arrays.
- source/results/link_grid.csv fixes original cell membership, depth and audit fields. source/etopo_shelf.npz supplies ETOPO1 nodes. source/sors.csv holds station aggregates. source/results/external_daily.csv supplies archived daily error summaries. These are inputs, not fully rederived from raw sensor records.
- The two external manifests describe satellite and in situ inputs. Reprocessing uses four monthly iQuam files and four daily AMSR2 files in 2024. Check all eight hashes. analysis/common.csv holds two rows per shared cell and day. Station daily values and predictions are in analysis/station.csv.
- Inspect analysis/audit.csv, annual_scores.csv, predictions7.csv, coefficients.csv, matched_pairs.csv, confounding.csv and delete_block.csv alongside the summary metrics. The paper reports annual medians for association and pooled RMSE for gains.

## 投稿前核对

作者顺序、英文单位和邮编、通讯作者邮箱与电话、基金和利益冲突暂未填写。提交前由作者核实署名、数据许可、生成式 AI 使用声明和参考文献，确认期刊最新模板及图件要求。若要主张七天技巧排名获得独立验证，还需跨季节、多年重复的同格观测。当前稿件未作这一主张。
