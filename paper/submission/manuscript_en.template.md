# Spatial aggregation and observation-source dependence in retrospective sea surface temperature prediction in the Yellow–Bohai Sea

## Abstract

Skill against a regional sea surface temperature (SST) analysis need not transfer to local observations. We assess this distinction in the Yellow–Bohai Sea using NOAA OISST, AMSR2 retrievals and buoy observations. Models were fitted, selected and calibrated in separate historical periods, then frozen before acquiring January–August 2026 targets. On retrospective regional OISST, one-, seven- and thirty-day RMSE improvements over anomaly persistence were 21.1%, 2.4% and −16.2%. Corresponding nighttime AMSR2 improvements were 0.38%, 1.14% and 0.67%; all original thirty-day-block intervals included zero. A forecast-locked 2023–2025 extension yielded a 7.6% thirty-day improvement for a spatial ExtraTrees control on sampled nighttime AMSR2, supported by its specified Holm-adjusted comparisons. In an adjacent northern Eastern China Sea subregion, regional anomaly-transfer models had larger thirty-day instrument errors than a fixed grid anomaly-decay reference. Exact matched-loss identities describe how verification-source differences can reverse comparative advantage. Buoy comparisons remain descriptive because record-level OISST input overlap is unresolved and iQuam quality control uses SST analysis references. Crucially, the documented OISST final-analysis bias correction uses a centred observation window, and historical issue-time inputs were not reconstructed. These scores therefore establish retrospective archive comparisons, not operational forecast skill. Some heat/wind-tree refits differed when preprocessing was re-estimated, while the principal spatial comparison retained its sign under the predefined numerical probes. The findings bound improvements by target, spatial support and information availability without identifying error-free truth or a physical mechanism.

**Keywords:** sea surface temperature; Yellow Sea; Bohai Sea; autoregression; forecast verification; microwave remote sensing; observational discrepancy

## 1. Introduction

The evaluation of a sea surface temperature forecast depends on the spatial support, sampling time and measurement characteristics of its target. An area mean, a gridded analysis and a satellite retrieval represent different quantities, even on the same nominal grid. In shallow shelf seas, averaging can suppress local variability, while microwave quality screening limits the coastal observations available for comparison. A forecast that performs well for the regional mean of its training product may therefore offer little improvement at locations sampled by another instrument.

SST forecasts use statistical, machine-learning and dynamical approaches. Wolff et al. (2020) evaluated statistical and machine-learning models with atmospheric information, and Jacox et al. (2022) studied seasonal marine-heatwave forecasts. The interpretation of forecast accuracy also depends on the verification target: SST intercomparisons are sensitive to reference selection, quality control and spatial representation (Huang et al., 2023). Comparing forecasts across observation sources can therefore reveal whether an apparent improvement extends beyond one target.

The Yellow Sea also offers a setting in which to distinguish daily statistical persistence from ocean memory. Liu et al. (2026) reported winter-to-winter SST anomaly reemergence in the Yellow Sea. Daily surface autocorrelation alone cannot establish that mechanism. We use lagged surface associations to describe the forecasting environment without attributing an autoregressive coefficient to a heat-budget process.

NOAA OISST supplies a spatially complete analysis for consistent historical modelling (Banzon et al., 2016; Huang et al., 2021). AMSR2 supplies a separate microwave measurement pathway, but matching these sources does not create an error-free SST standard. Infrared and microwave products can have condition-dependent differences (Castro et al., 2008; Gentemann, 2014). Moreover, RSS AMSR2 version 8.2 uses reference SST information in drift calibration (Wentz, 2021). Independence of the measurement instrument must consequently be distinguished from independence of all processing and reference information.

This study asks three linked questions. First, does a historical statistical model retain its improvement over anomaly persistence in a later, frozen temporal evaluation? Second, how does the observed improvement change between an area mean and matched local grid cells? Third, how do contemporaneous differences between analysis and retrieval affect absolute forecast loss and relative model advantage? We address these questions using common forecasts, common scoring support and exact loss accounting in an auditable regional analysis. The model families and algebraic identities are established methods; we do not claim a new forecasting algorithm or a general solution to observational error identification.

## 2. Data and experimental design

### 2.1 Study domain and OISST record

The study domain follows the Marine Regions IHO sea-area polygon MRGID 4303 (Flanders Marine Institute, 2018). Because this polygon includes the Bohai Sea, we refer to the domain as the Yellow–Bohai Sea. OISST subsets span 31–42°N and 117–128°E at 0.25° resolution. The fixed mask contains 651 polygon-selected ocean cells present on 1 January 2010. Earlier exploratory analyses using a rectangular domain and an interior polygon subset remain in the repository.

The record spans 1 January 2010 to 31 August 2026, with 6,087 dates and no gaps in the fixed ocean-cell cube. Regional means use cosine-latitude weights and require at least 80% of the domain weight to be valid. The 200 monthly subsets were extracted from NOAA PSL annual OISST archive files: 192 for 2010–2025 and eight for 2026. Acquisition URLs and SHA-256 checksums identify these retrieved archive versions; they are not a collection of historical real-time issuance files. OISST is an analysis rather than a direct observation at every cell. Its operational inputs changed over the record, so the observing system cannot be treated as invariant; the NOAA product documentation describes that history.

### 2.2 Separation of estimation, selection and evaluation

The historical exploration compared seasonal, persistence, autoregressive and regularized models across separate evaluation periods. For the frozen specification, coefficients were estimated on 2010–2019, models were selected on 2020–2021, and intervals were calibrated on 2022. The 2023–2025 historical scores were available before the 2026 temporal exercise. Selected methods, coefficients, seasonal templates and interval radii were recorded in a versioned protocol before the 2026 target files were acquired; none were refitted, reselected or recalibrated on those targets.

Forecasts have nominal lead times of 1, 7 and 30 days. For a forecast valid on date d, the latest input is indexed by the origin d−h. As that index advances, the model reads earlier analysis dates, with no entries between its own origin and target. This restricts model indexing, not the observation times used to produce each analysis. Candidate orders and ridge penalties were selected using seven-day RMSE. The frozen one-day method is a ridge model with seasonal harmonics and a trend; the seven- and thirty-day methods use a seasonal-trend autoregressive model. Exact parameters and the original comparison inventory are supplied in machine-readable files.

This design tests later-date transfer within a retrospective analysis archive, conditional on earlier exploration. NOAA describes preliminary OISST as available after about one day and final OISST after about two weeks. The documented v2.1 satellite bias correction uses a centred fifteen-day observation window (Huang et al., 2021, p. 2926). Thus a calendar-date restriction on model inputs does not reconstruct the information available at the nominal forecast origin. For one- and seven-day leads, the target date can lie within the documented origin-analysis correction window; this identifies a potential information pathway, not confirmed ingestion of a particular target observation. Thirty-day targets lie beyond that specific window, but the origin analysis was still unavailable at the nominal issue time. All reported leads therefore describe retrospective archive prediction. We have neither quantified the effect of this availability mismatch nor established its direction for model rankings. The 2026 interval ends in August and does not represent a complete annual cycle.

### 2.3 Independent-instrument verification

External verification uses the RSS GCOM-W1 AMSR2 daily environmental suite, version 8.2 (Wentz et al., 2021). All 243 daily source files for January–August 2026 were acquired. The ascending and descending passes are analysed separately; they correspond approximately to afternoon and nighttime local sampling. Native 0.25° cell centres coincide with the acquired OISST centres, allowing matching without spatial interpolation. Matching by UTC date does not make an OISST daily analysis and a satellite pass simultaneous measurements. The microwave footprint also exceeds the nominal grid spacing.

The external protocol was frozen before the AMSR2 target values were read, but after the OISST 2026 outcomes had been inspected. No interpolation, bias adjustment, coverage threshold modification or model recalibration was performed in response to the AMSR2 results. A valid cell must belong to the fixed ocean mask, have finite SST within −3 to 35°C and a valid UTC hour in [0,24), and have zero land, coast, sea-ice and no-observation flags. A date requires at least 20 matched cells, with a minimum of 120 scoring dates per pass and horizon.

The resulting support consists of 225 nighttime dates with 46,393 cell–date pairs and 215 afternoon dates with 49,079 pairs. Median valid fractions of the fixed domain weight are 34.4% and 35.4%, respectively. These are quality-screened, predominantly offshore samples. They cannot be interpreted as full-basin external mean temperatures or as coastal validation. Day-specific weights are normalized over the available common cells; dates then receive equal weight in the final loss. Satellite cells are not treated as independent statistical replicates.

RSS processing uses Reynolds SST information for drift calibration. The current NOAA OISST input documentation lists infrared satellite and in situ inputs rather than AMSR2, but shared reference information remains possible. We therefore use the term independent-instrument verification and do not assert full statistical independence. A complete official file for 5 February 2026 was independently decoded using the NetCDF interface; SST, measurement times and all four masks matched the range-read subsets exactly. This check addresses decoding integrity, not the geophysical accuracy of either product.

### 2.4 Locked three-year extension and in situ point verification

To extend beyond the partial 2026 annual cycle, we fixed seven spatial forecast series, including two stronger controls, before acquiring AMSR2 observations for all 1,096 dates of 2023–2025. Their forecast-array hash, fitted-model hashes and comparison family were publicly committed on 10 October 2026. Acquisition completed on 15 October, without changing model parameters, thresholds or bias corrections. Previous OISST outcomes and 2026 AMSR2 outcomes had already been viewed. This is therefore a pre-acquisition external-source extension conditional on prior exploration; it does not create an untouched OISST test. The original 2026 frozen comparisons remain a separate evidence stage.

The same instrument version, fixed mask and quality criteria are retained. The new primary sample has {{confirmation_night_days}} nighttime dates and {{confirmation_night_pairs}} cell–date pairs, with {{confirmation_annual_days}} dates in 2023, 2024 and 2025, respectively. Median nighttime valid domain weight is {{confirmation_weight_percent}}%. Afternoon scores and seasonal strata are descriptive sensitivities. Missing source files, failed transfers and valid-but-insufficient daily support are tracked separately; source acquisition completeness does not imply complete geophysical sampling.

A separate protocol fixed all 36 monthly iQuam version-2.10 file URLs and point-matching rules before reading these in situ SST targets (NOAA/NESDIS/STAR, 2026). Best-quality (`quality_level=5`) thermometric drifting, moored, high-resolution drifter and CRW buoy records are matched to the nearest fixed ocean-cell centre within 20 km on the same UTC date. Nighttime and daytime follow the provider's flag. Kelvin values are converted to Celsius without adjustment. Losses are first averaged within platform type, identifier and UTC date, then equally across platforms within a date, and finally equally across dates. Thus frequent hourly sampling does not give a platform-day greater total weight, although its within-day loss still depends on the retained observations. Temperatures are not averaged before squared loss. A frozen minimum of 60 nighttime dates in each year defines coverage eligibility; point-support results remain descriptive.

iQuam is a third measurement pathway with important dependencies: its quality control uses analysis references, including Reynolds and CMC SST (Zhang et al., 2021), and buoy measurements may overlap OISST inputs. A targeted audit matched all 24 accepted records for platform 2200101 on 1 January 2023 to archived ICOADS-D observations. This confirms shared upstream records for that platform-day, but not their acceptance or weight in any particular OISST analysis. Final-analysis inclusion remains unresolved, and no demonstrably excluded subset was identified. The accepted drifting and coastal-moored records lack record-level measurement depths, preventing an explicit depth-matched comparison. Same-UTC-date and nearest-cell matching also leave temporal and spatial representativeness differences.

NOAA's [provider notice](https://www.star.nesdis.noaa.gov/socd/sst/iquam/) states that SST team members have not monitored the data since 31 May 2025. Availability of later monthly files therefore does not establish continuing human review or an unchanged observing system. The fixed June 2025 file also has an fv00.0 suffix, below the provider's usual final-file version convention. We retain that file and the frozen automated quality threshold, report actual coverage, and treat this as a version-tracking limitation rather than proof of invalid observations. Supplementary Section S16 reports source tracing and duplicate-record checks. We do not treat iQuam as statistically independent held-out truth or infer individual product error variances from these sources.

### 2.5 Exploratory forcing and adjacent-sea extension

A subsequent retrospective extension adds NOAA PSL NCEP/NCAR Reanalysis 1 daily surface fields for 2010–2025 (Kalnay et al., 1996): downward/upward shortwave and longwave radiation, latent/sensible heat flux and 10-m zonal/meridional wind. Annual files are retrieved from the official public file service, cropped to 22–44°N and 115–135°E, and verified for source identity, units, daily completeness and response/subset checksums. These fields use the 192 × 94 Gaussian grid, approximately 1.9° spacing, rather than the SST grid. Each fixed SST ocean centre is assigned its spherical nearest Gaussian centre, retaining the SST cosine-latitude weights. This is a coarse coastal forcing proxy; no land-fraction correction is available.

The destination is the intersection of Marine Regions Eastern China Sea MRGID 4302 with the original cached SST box. Its 230 first-day ocean cells have centres spanning 31.125–33.125°N and 120.875–127.875°E and do not overlap the 651 source cells. This northern subregion was fixed for cache availability before new model scores; no basin-wide destination SST acquisition is used. It is neither the complete Eastern China Sea nor a geographically distant test. NOAA reports that Reanalysis 1 production ended on 17 March 2026; forcing comparisons therefore use the complete 2023–2025 years. SST-only transfer additionally reports January–August 2026. No missing forcing is filled or spliced to another product. The design and availability amendments are recorded locally, without a claim of a public prospective freeze.

## 3. Methods

### 3.1 Regional forecasts and their spatial projection

Let R(d) denote the locked regional OISST mean and r̂(d|o) its forecast from origin o=d−h. Let Oᵢ(o) denote the OISST value at grid cell i on that origin. The frozen regional forecast is evaluated locally through

**Fᵢ(d|o) = Oᵢ(o) + r̂(d|o) − R(o).**  (1)

The rule preserves the origin spatial field and applies the same predicted regional increment at every cell. It is a zero-fit projection, not a fitted local forecast. The frozen anomaly-persistence baseline uses the same rule with its own regional forecast. Raw grid persistence supplies an additional reference. Thus the external comparison tests whether an estimated regional increment improves the persisted origin field on the sampled cells, rather than whether a purely regional model reproduces local spatial evolution.

### 3.2 Retrospective spatial control

After viewing the original OISST and AMSR2 results, we designed an initial spatial extension to examine the adequacy of that projection. This initial analysis is explicitly retrospective. It is computationally separated from the original frozen results: it estimates coefficients, seasonal fields and spatial modes only on 2010–2019, selects candidates only on 2020–2021, and evaluates them on 2023–2025 and January–August 2026. This restriction prevents future values from entering fitted parameters; it does not make the initial evaluation an untouched confirmatory test. Its specification was subsequently retained for the forecast-locked three-year external extension described below.

For each cell, three annual harmonics represent the seasonal cycle, with and without a linear trend. Cosine-latitude weighting is applied before estimating empirical orthogonal functions (EOFs), following standard spatial decomposition principles (Hannachi et al., 2007). Candidate ranks are 1, 3, 5 and 10; autoregressive orders are 1, 3 and 7. Candidates with unstable retained-mode autoregressions are excluded. The retained anomalies are propagated autoregressively, while unresolved origin anomalies persist. Specifically, with seasonal field C(d), origin anomaly a(o), retained weighted EOF reconstruction operator B and modal scores z,

**Fᴱᴼᶠ(d|o) = C(d) + a(o) + B[ẑ(d|o) − z(o)].**  (2)

The same candidate grid and seven-day area-weighted grid loss determine one spatial specification for all horizons. The selected control has rank {{spatial_rank}}, order {{spatial_order}} and trend inclusion {{spatial_trend}}, captures {{spatial_variance_percent}}% of training anomaly variance, and has selection-period seven-day RMSE of {{selection_rmse}}°C. A grid-specific seasonal anomaly-persistence baseline uses the no-trend seasonal field estimated on the same training period. The spatial control diagnoses target-scale effects and omitted spatial evolution; it does not establish superiority over dynamical or multivariate machine-learning forecasts.

### 3.3 Common-support errors and exact loss accounting

RMSE is the square root of the mean daily weighted squared error. We report skill as 1−RMSE(model)/RMSE(baseline), with positive values indicating improvement. Each comparison uses identical dates, masks and weights. Evaluations are separated into the complete regional mean, the complete fixed grid, OISST on AMSR2-matched cells, and AMSR2 on those same cells. Comparing the latter two holds sampling support fixed while changing the verification source. Comparing a full-grid mean squared error with a regional-mean squared error illustrates the effect of aggregation, although their skill ratios additionally depend on baseline performance.

For a matched cell and date, define eᵢ=Fᵢ−Oᵢ and δᵢ=Oᵢ−Aᵢ, where A denotes AMSR2. With normalized weights wᵢ, the exact identity is

**Lᴬ(F) = Σwᵢeᵢ² + Σwᵢδᵢ² + 2Σwᵢeᵢδᵢ.**  (3)

The three terms are forecast loss against matched OISST, squared product discrepancy and their signed interaction. The interaction can offset or amplify the discrepancy term, which is neither an estimate of AMSR2 measurement error nor an external error floor. A second decomposition expresses daily external MSE as the squared weighted mean error plus weighted spatial error variance. Both identities require no independence assumptions and are checked numerically for every scored date.

For baseline forecast Fᵇ and model forecast Fᵐ, define Dᴼ=Lᴼ(Fᵇ)−Lᴼ(Fᵐ), with Dᴬ defined analogously. Then

**Dᴬ − Dᴼ = 2Σwᵢ(Fᵇᵢ−Fᵐᵢ)δᵢ.**  (4)

Equation (4) shows that product discrepancy alone does not determine model ranking. The change in squared-loss advantage depends on how that discrepancy aligns with the difference between forecasts. We use frozen regional anomaly persistence as the reference here and report grid-specific persistence separately for the spatial-model comparison. Neither identity recovers latent true SST from two imperfect products.

### 3.4 Uncertainty, interval scores and stratified diagnostics

The original inference resamples paired daily losses in calendar blocks, preserving common support and gaps. Its confidence intervals use 1,000 replicates with 30- and 60-day blocks. Forecasts overlap and SST errors persist, so dates and cell–date pairs are not treated as independent. The block approach follows dependence-aware resampling principles (Künsch, 1989); approximate stationarity remains an assumption for the eight-month sample.

A secondary analysis uses 1,999 centered circular-block replicates for two-sided tests of equal mean squared loss. For each block length, Holm adjustment covers six comparisons: three horizons for regional OISST and three for nighttime AMSR2 (Holm, 1979). Afternoon results are descriptive. These tests supplement the original intervals; they do not confirm the retrospective extensions or remove sensitivity to seasonality and block choice.

We evaluate the previously calibrated symmetric 95% regional intervals by their empirical coverage, width and interval score (Gneiting and Raftery, 2007). The score penalizes both excess width and observations outside the interval; lower values are better. Nominal coverage is not guaranteed under distribution shift or serial dependence. The interval radii are not recalibrated on 2026 data.

Seasonal diagnostics use DJF, MAM, JJA and SON, with no imputation of the unavailable 2026 SON period. Training-only lagged correlations are calculated from regional residuals after removal of the estimated seasonal cycle and trend. Product discrepancies are also stratified by the distance to the nearest initially missing OISST cell centre within the acquired box. This is a grid-to-land proxy, not an exact coastline distance or a bathymetric classification; offshore sampling and missing coastal observations remain explicit limitations.

### 3.5 Stronger controls and the new comparison family

All controls use the same OISST history and retain the already selected rank-10 EOF basis and seasonal field. The first new control is a coupled ridge vector autoregression (VAR) on retained modal scores. Orders 1, 3 and 7 and penalties 0.0001, 0.001, 0.01 and 0.1 are fitted on 2010–2019; unstable companion matrices are excluded. The selected order-one model has penalty 0.0001 and spectral radius 0.9458. It propagates all retained scores together, allowing cross-mode linear associations omitted by separate autoregressions.

The second control estimates modal increments directly with multi-output extremely randomized trees (Geurts et al., 2006). Its 47 predictors comprise ten modal states at origin lags 0, 1, 6 and 13 days, three known target-date sine/cosine pairs and elapsed time. Each candidate has 200 trees; minimum leaf sizes 5, 20 and 50 and feature fractions 0.5 and 1.0 define six candidates. Increment targets are standardized using training data alone. Separate one-, seven- and thirty-day estimators use targets ending no later than 31 December 2019. Seven-day complete-grid loss during 2020–2021 selects the common leaf/feature specification (5 and 0.5); it is retained at every horizon. No analysis values indexed after an individual forecast origin enter that forecast. Atmospheric predictors are not included.

New primary inference comprises three spatial models (EOF–AR, coupled VAR and ExtraTrees) at three horizons, each against grid-specific anomaly persistence on pooled nighttime AMSR2 losses for 2023–2025. The nine comparisons were specified before acquisition. We use 1,999 paired circular calendar-block replicates, seed 20261010, with 30- and 60-day blocks. Holm correction applies separately to each nine-comparison family for the two block choices. Reported 95% intervals are pointwise, not simultaneous, and need not agree with multiplicity-adjusted tests. Annual, seasonal, afternoon and buoy analyses are descriptive. This family is distinct from the earlier six-comparison secondary analysis and is not enlarged or reduced after viewing results. The known origin histories and deterministic calendar features make these stronger same-input controls; the comparison does not establish superiority to forcing-informed or operational ocean forecasts.

### 3.6 Past-forcing ablation and unchanged-parameter transfer

All new models predict the direct SST increment from origin d−h to target d. The common 17 SST/calendar features comprise origin SST; lags of 1, 7 and 30 days; trailing 7- and 30-day means, standard deviations and changes; three target-date harmonic pairs; and elapsed time. The heat group adds trailing 1-, 7- and 30-day means of Q = SW↓−SW↑+LW↓−LW↑−LH↑−SH↑, in W m⁻², positive into the ocean. The heat/wind group additionally includes the same windows of regional daily-mean u, v and their vector magnitude. The latter is not daily-mean scalar wind speed or wind stress. All forcing windows end no later than origin minus one day. This restriction guards the calendar information set; it does not reconstruct operational availability or make reanalysis independent of its prescribed SST.

Ridge penalties {0.01, 0.1, 1, 10} and ExtraTrees minimum leaves {5, 20, 50} are compared separately for each feature group using only source-region seven-day RMSE in 2020–2021. Trees use 200 estimators and all features per split. Every horizon is fitted on targets ending by 31 December 2019, with training-only scaling. Direct transfer applies the identical source model and scaler to destination inputs. It still requires recent destination SST and, for forcing groups, past destination reanalysis; no absence-of-local-input claim is made. Destination-local reference fits use destination 2010–2019 labels with source-selected hyperparameters; destination errors never select a source or local hyperparameter. A destination-local harmonic/trend anomaly-persistence benchmark uses destination training data. Raw persistence and every family/group/horizon are retained.

Forcing increments are compared against their matched SST-only family and fitting mode, rather than only a persistence benchmark. Thirty- and sixty-day paired calendar blocks and Holm adjustment cover all 36 contrasts: two forcing groups × two families × three leads × three domain/fitting contexts. All are exploratory after earlier outcomes were viewed. Additional source-region AMSR2 projection scores are descriptive and involve no new selection or testing. This initial geographic-transfer stage is evaluated against OISST only; Section 3.8 describes the subsequent destination-instrument extension. After raw transfer failures were viewed, a separate descriptive reference calibrated destination feature and increment location/scale using 2010–2019 histories, retaining source regression/tree coefficients. This locally calibrated reference has no additional selection or significance test and is not included in the original 36 contrasts.

### 3.7 Expanded source selection and climatology-assisted transfer

{{anomaly_methods_text}}

### 3.8 Destination instrument verification and spatial decay references

{{destination_methods_text}}

### 3.9 Numerical and reproduction audit

A retrospective audit separately tested repeated fits, algebraically equivalent seasonal calculations and predefined one-step float64 parameter perturbations. Protocols fixed comparisons before their scored runs. The spatial experiment retained the original seasonal field and EOF basis, selected hyperparameters, random seed, and two-worker tree setting. It tested all three leads using common dates and cells. Paired thirty- and sixty-day calendar blocks with 1,999 resamples retained the full spatial loss within each date. These pointwise descriptive intervals form no new confirmatory family. Supplementary Sections S17–S18 distinguish this sensitivity from per-model reconstruction and unresolved historical discrepancies.

## 4. Results

### 4.1 Frozen temporal skill and external transfer

The one-day regional forecast has 2026 RMSE of 0.1213°C, compared with 0.1538°C for anomaly persistence. Its 21.1% improvement has an original thirty-day-block 95% interval of 14.5–27.3%. At seven days, RMSE is 0.5762°C and the 2.4% improvement has an interval of −13.0–16.6%. At thirty days, RMSE is 0.7476°C; skill is −16.2%, with an interval of −41.3–4.1%. Only the one-day regional archive-score gain is supported consistently by the original dependence-aware uncertainty analysis. This interval does not account for issue-time availability or observation-processing dependence.

**Table 1. Original frozen retrospective 2026 results.** Inputs are archive analyses, not reconstructed issue-time products. Regional OISST scores use 243 dates. External scores use matched nighttime cells on 225 dates. Skills are percentages relative to the frozen regional anomaly-persistence baseline and its corresponding spatial projection. The different spatial supports prevent treating the two RMSE columns as measures of one identical target.

{{primary_table}}

Nighttime AMSR2 RMSE is 2.1108, 2.2264 and 2.3533°C for the three horizons. Improvements over the matched projection baseline are only 0.38%, 1.14% and 0.67%. All original thirty-day-block intervals include zero. The sixty-day-block interval for the one-day improvement is slightly above zero, while the thirty-day-block interval is not; this result is block-sensitive and is not presented as robust external success. Afternoon RMSE is 1.8457, 2.0174 and 2.1396°C, with small improvements of 0.47%, 0.95% and 1.34%. Day and night are different retrieval samples, not randomized observations of a diurnal treatment.

### 4.2 Dependence on aggregation and spatial representation

Figure 1 shows the forecasts against four targets. When regional and grid errors use the same cells, weights and dates, averaging local errors before squaring removes their within-domain variance from the regional loss. The plotted full-region and satellite-matched samples have different support, however, so their RMSE differences cannot be attributed to aggregation alone. The matched-grid OISST and AMSR2 panels use a common daily mask to isolate the change in verification source. The full regional mean is not recomputed from the restricted external sample.

![Figure 1. Forecast errors across four target definitions.](evaluation_scales.png)

**Figure 1.** January–August 2026 RMSE for the frozen regional forecast and its persistence baseline, grid-specific anomaly persistence, and the retrospective EOF–AR increment control. The bottom panels use identical nighttime dates and cells. Vertical ranges differ by panel; numerical errors must be read from their axes. Smaller regional RMSE should not be interpreted as equivalent accuracy at individual locations.

**Table 2. Spatial forecast comparison against complete-grid OISST.** Skills are fractions relative to grid-specific anomaly persistence, not percentages. The 2023–2025 and 2026 columns are retrospective evaluations of the new spatial control.

{{spatial_comparison_table}}

The new EOF–AR control has nighttime external RMSE of {{eof_external_rmse}}°C at 1, 7 and 30 days. At thirty days, its complete-grid 2026 RMSE is 1.1102°C, compared with 1.2172°C for grid-specific anomaly persistence and 1.3366°C for the frozen regional projection. The corresponding gain against grid-specific persistence is 8.8%, while the frozen regional projection loses 9.8%. The same spatial control gains 3.8% at thirty days during 2023–2025, but loses 0.8% at seven days; its improvement is not uniform across horizons. On nighttime AMSR2 in 2026, the spatial control gains 8.9% against grid-specific persistence and 7.5% against the frozen regional persistence projection. Descriptive thirty-day skill intervals against grid-specific persistence include zero for complete-grid OISST at both block lengths, while the nighttime AMSR2 intervals are positive. These retrospective comparisons indicate that spatially varying increments deserve further testing; they are not confirmatory success claims. Complete intervals appear in Supplementary Table S8. The standard EOF expansion leaves unresolved origin structure intact, and its selected rank does not establish the number of physical ocean processes. Supplementary Table S1 reports every candidate's selection score, and Figure S1 shows the fitted modes without assigning them mechanistic labels.

### 4.3 Product discrepancy and transfer of relative advantage

Contemporaneous OISST–AMSR2 RMS differences are 2.0893°C for the nighttime sample and 1.8136°C for the afternoon sample. Mean OISST-minus-AMSR2 differences are −0.7225°C and −0.8747°C. These magnitudes are substantial relative to short-range regional OISST errors, but the comparison involves local matched samples and product representativeness. It cannot attribute the discrepancy uniquely to either instrument, analysis smoothing, acquisition time or calibration.

**Table 3. Exact nighttime loss decomposition for the frozen selected projection.** All terms are in °C² and are averaged over the same 225 daily masks. The signed interaction is part of the total, rather than a residual interpreted as unexplained noise.

{{decomposition_table}}

The ratio of squared discrepancy to total external MSE is {{discrepancy_ratios}} at 1, 7 and 30 days. Because the interaction is signed, these ratios do not partition independently attributable error. The maximum absolute residual of the numerical identity is {{identity_tolerance}}°C². Figure 2 shows both satellite passes for the frozen forecast and spatial control.

![Figure 2. Matched forecast loss, product discrepancy and signed interaction.](loss_decomposition.png)

**Figure 2.** Bars show positive and negative components of equation (3). Black markers give total external MSE. Separate stacking of negative components preserves the signed identity. Product discrepancy is not an external error floor.

**Table 4. Change in nighttime squared-loss advantage when the verification source changes.** Advantage is baseline loss minus model loss; positive values favour the model. The final column is the exact product-discrepancy perturbation in equation (4), all in °C².

{{transfer_table}}

At thirty days, the frozen selected projection is worse than its baseline on matched OISST: Dᴼ=−0.2614°C². On exactly the same dates and cells, its advantage becomes positive against AMSR2: Dᴬ=0.0748°C². Equation (4) attributes this sign reversal to a 0.3362°C² discrepancy perturbation. The spatial control has positive thirty-day advantages on both products, but its advantage increases from 0.2682 to 0.8067°C² when the verification source changes. Thus product discrepancy does more than inflate absolute errors; it can change comparative conclusions even under identical sampling support.

A small external percentage skill can arise because a large baseline loss dilutes an absolute advantage or because the discrepancy interaction changes the advantage itself. Both effects remain in the reported values, with no post hoc bias correction. Figure 3 maps differences where observations are available; unobserved cells are excluded.

![Figure 3. Spatially heterogeneous OISST–AMSR2 differences.](product_spatial_diagnostics.png)

**Figure 3.** Per-cell bias and RMS difference for quality-screened afternoon and nighttime pairs during January–August 2026. Grey cells show the fixed OISST ocean domain without matched observations. Maps are descriptive summaries over available dates. Sample counts accompany the machine-readable cell table; mapped cells are not independent replicates, and the absent coastal support limits geographical inference.

### 4.4 Dependence-aware and seasonal checks

The secondary inference preserves original forecasts and applies multiplicity adjustment to the specified six-comparison family. The one-day regional comparison has adjusted p=0.003 for both block specifications. All nighttime external adjusted p values exceed 0.23. The secondary thirty-day-block one-day external interval is just above zero, unlike the original 1,000-replicate interval; this near-boundary Monte Carlo sensitivity and the adjusted test do not support a robust external improvement. Complete values appear in Supplementary Table S2, and Figure S2 shows block-length effects. Statistical adjustment is conditional on the resampling approximation and does not repair prior viewing of the extension evaluation periods.

The seasonal RMSE and bias table separates three complete historical test years from the incomplete 2026 annual cycle. Frozen seven-day intervals cover only 87.0% of summer targets, compared with 100% in January–February. Their summer interval score is 4.4802°C, worse than the persistence score of 3.6009°C despite a slightly narrower interval. Thus nominal 95% calibration does not establish uniform seasonal uncertainty quality. Training thirty-day residual correlations are 0.456 in DJF and 0.458 in MAM, compared with 0.095 in JJA and 0.047 in SON. These surface associations do not establish the subsurface reemergence mechanism documented by Liu et al. (2026). Complete values are supplied in Supplementary Tables S3–S5.

![Figure 4. Seasonal regional errors by forecast horizon.](seasonal_diagnostics.png)

**Figure 4.** Seasonal RMSE for the frozen regional forecast, its anomaly-persistence baseline and the retrospective spatial control. SON is unavailable in 2026. The 2026 DJF sample contains January and February only, whereas the historical DJF sample includes December; comparisons across these rows are descriptive.

### 4.5 Three complete years and stronger spatial controls

{{confirmation_results_text}}

**Table 5. Locked three-year nighttime AMSR2 comparisons.** Skill is relative to grid-specific anomaly persistence. Intervals are pointwise percentages using 60-day blocks; adjusted p values refer to the pre-acquisition nine-comparison family. The supplement reports both block choices and every model/horizon.

{{confirmation_primary_table}}

![Figure 5. Three-year errors across verification targets.](multiyear_sources.png)

**Figure 5.** All models use identical date/cell support within each panel. Complete-grid OISST, matched nighttime OISST, the same nighttime AMSR2 cells and afternoon AMSR2 are distinct targets. Scores retain equal date weights and the frozen quality gate. The new external years were acquired after forecasts were locked, whereas their OISST outcomes were already known.

### 4.6 Buoy point-support verification

{{insitu_results_text}}

**Table 6. Descriptive nighttime buoy verification.** Skill is relative to grid-specific anomaly persistence on the same platform-day support. These values carry no additional significance claim and do not establish full-basin or statistically independent validation.

{{insitu_primary_table}}

{{buoy_robustness_source_text}}

### 4.7 Past-forcing information and adjacent-shelf transfer

This first finite-grid extension is retained in full. Section 4.8 reports the subsequent expanded-grid and anomaly-normalization sensitivity; its improved scores do not replace these earlier failures.

{{process_results_text}}

**Table 7. SST-only transfer without destination parameter fitting, 2023–2025.** All RMSE values are °C on the same 1,096 dates. Local fits and the local anomaly-persistence reference have destination training information; direct transfer retains source coefficients and scaling. The northern Eastern China Sea covers 230 cells, not the full basin. Full forcing, annual, seasonal and 2026 results accompany the supplement.

{{process_transfer_table}}

![Figure 6. Past-forcing information relative to matched SST-only controls.](past_forcing_ablation.png)

**Figure 6.** Positive values indicate RMSE reduction after adding past heat or heat/wind features. Each panel retains both model families and all leads. Bars are pointwise 95% intervals from 60-day blocks; they are not simultaneous intervals or evidence of causality. Adjusted p values for the 36 exploratory contrasts are archived separately.

### 4.8 Anomaly normalization, candidate sensitivity and simple decay controls

{{anomaly_results_text}}

**Table 8. Expanded-grid SST-only transfer and simple decay references, 2023–2025.** RMSE is °C on 1,096 common dates. Raw and anomaly models use source-selected hyperparameters, without destination optimization. Anomaly transfer uses destination training climatology/scale; local AR(1) also estimates its decay coefficient locally, whereas source AR(1) transfers the source coefficient. Complete partial-year and pointwise interval results appear in Supplementary Table S17.

{{anomaly_transfer_table}}

![Figure 7. Climatology-assisted transfer and fixed simple controls.](anomaly_transfer_controls.png)

**Figure 7.** Both families and all leads are retained for three full years and a separate eight-month period. Every climate/trend, scale and decay coefficient uses 2010–2019 only. The expanded candidate search is source-only, but the design follows inspection of earlier outcomes. These are retrospective same-product destination comparisons. Lines connect the three evaluated leads and do not interpolate daily skill. No new significance claim is attached.

### 4.9 Destination instruments bound regional transfer skill

{{destination_results_text}}

{{buoy_robustness_destination_text}}

**Table 9. Northern ECS nighttime AMSR2 verification, 2023–2025.** All RMSE values are °C on 896 common dates. The projected reference retains origin spatial offsets, while the grid reference separately damps each cell's anomaly around its training seasonal/trend fit. This distinguishes spatial representation from the regional increment model's complexity. Full eighteen-comparison inference appears in Supplementary Table S18.

{{destination_primary_table}}

![Figure 8. Destination instrument and matched-analysis comparisons.](destination_instrument_comparison.png)

**Figure 8.** Source-selected anomaly models and three fixed simple references at all evaluated leads. The first two panels share satellite dates, cells and weights; buoy records have separate point support and equal platform-day/date weights. Grid references use destination 2010–2019 seasonal coefficients and an unchanged source regional AR(1) coefficient. Lines connect evaluated leads. Full methods, passes and periods are retained in the aggregate tables.

### 4.10 Numerical sensitivity and limits of reconstruction

The regional tree audit retained 180 fits and 360 scores across both regions, three leads, raw and anomaly representations, and three feature groups. Identical-environment repeats differed only at floating-point accumulation precision. Deliberate one-step seasonal perturbations and equivalent arithmetic produced a maximum single-date prediction change of 0.1313°C and a maximum pooled RMSE change of 0.00363°C. These maxima occurred in different comparisons; tested ranks and baseline-skill signs were unchanged. For a source-region seven-day heat/wind model, the perturbation reached 28.3% of its small RMSE deficit to persistence, whose skill interval crossed zero. Replaying stored models succeeded, but re-estimating preprocessing before fitting nine anomaly heat-and-wind cases changed predictions by up to 0.09833°C. A follow-up diagnostic recovered their original tree arrays and predictions when archived seasonal coefficients and scales were supplied. This localizes the discrepancy to preprocessing changes propagated through training; it does not explain the historical origin of the coefficient differences or establish complete upstream reconstruction.

The source EOF tree audit comprised 21 fits and 126 scores, including unchanged repeats, equivalent seasonal summation, and one-step perturbations of a specified single intercept or all grid intercepts. Repeated fitting reproduced the stored forecasts. Controlled numerical variants changed tree structures despite identical float32 training inputs; double-precision target increments and their normalization differed. The largest tested stored grid prediction difference was 0.0600°C, whereas the largest aggregate RMSE difference was 0.00134°C. One close afternoon seven-day ranking changed from third to second; no tested baseline-skill sign changed.

For the principal 2023–2025 nighttime thirty-day comparison, skill ranged from 7.602% to 7.644%, around the original 7.617%. All corresponding pointwise block intervals remained above zero. This supports stability of that aggregate comparison within the specified probes, not stability of every prediction or an error bound across implementations. The audit did not refit the EOF basis or identify the origin of previously reported, unlocated numerical discrepancies. The broader regional-model audit and complete distributions, extreme dates and ranks are reported in Supplementary Section S17.

## 5. Discussion

### 5.1 What regional skill establishes

The frozen later-date evaluation supports a one-day improvement for the regional mean of the retrospective analysis archive. At thirty days, the selected model has a worse point estimate than anomaly persistence. Because final-analysis processing can use later observations, neither frozen parameters nor chronological indexing establishes operational predictive skill. The practical value of the one-day gain must be retested using products available at an explicit issue time. Regional scores also do not establish accuracy at local sites or across statistically independent observations.

The spatial control tests whether uniform regional increments miss local evolution. Grid-specific anomaly persistence provides a comparison that accounts for each cell’s seasonal cycle, while the additional spatial parameters bring estimation and extrapolation risks. Although fitting and selection precede the evaluation targets, the decision to investigate spatial controls followed inspection of the external scores. Confirmation therefore requires a later untouched period.

### 5.2 Verification source is part of the forecast question

Comparing regional and satellite RMSE alone does not reveal why forecast rankings change. On matched support, equation (3) separates analysis-based forecast error, contemporaneous product differences and their interaction. Equation (4) shows how the component of the product discrepancy aligned with the forecast difference changes the squared-loss advantage. A large product RMS difference need not reverse a ranking; a moderate one can do so when it aligns systematically with model increments.

These identities describe the observed errors; they do not identify true SST. The signed interaction rules out treating the squared product discrepancy as an irreducible lower bound. Similarly, the two-product mean bias does not prove that the microwave retrieval is biased warm relative to the ocean. Resolving instrument errors and representativeness would require carefully collocated in situ observations or additional independent information, with temporal and depth matching. The interpretation is consistent with previous analyses of SST reference and matching dependence (Huang et al., 2023), and with instrument-specific error characterization (Castro et al., 2008; Gentemann, 2014).

### 5.3 Physical interpretation and future confirmation

Short-range surface persistence and seasonal subsurface memory represent different scales of predictability. The daily lag diagnostics do not observe subsurface heat storage, mixed-layer depth or horizontal advection. The surface-flux features test whether coarse reanalysis adds predictive information; they do not measure heat-budget closure. The reported reemergence topic motivates separate subsurface observations, but it cannot explain an autoregressive score improvement without a heat-budget analysis. Our findings accordingly locate the predictive signal in the specified statistical targets without identifying its causal source.

The locked three-year extension improves annual coverage and introduces coupled linear and nonlinear controls; its positive thirty-day ExtraTrees result strengthens a specific same-input, sampled-instrument conclusion. It does not identify the physical cause of forecast skill. A further confirmation should retain issue-time forecasts into a subsequent period, include measurements excluded from analysis assimilation and shared-reference quality control where feasible, and compare the past-reanalysis ablation with genuinely available atmospheric forecasts and operational ocean-forecast controls. Such evidence would address observational dependence, mechanism and broader generalization that the present extension leaves unresolved.

### 5.4 Limits of the present evidence

The original frozen external record covers eight months; the extension adds three complete years but still excludes much of the coastal domain and samples only part of the basin on a typical date. In the original eight-month land-distance diagnostic, only five cell–date pairs across both passes fall in the less-than-50-km proxy bin; this finding is not extrapolated to the new years or to buoy coverage. Quality-conditioned availability can covary with environmental conditions. Equal daily weighting and common-support comparisons address fairness within each sample, but not missingness outside it. The coarse land-distance proxy cannot support a coastal contamination threshold or bathymetric mechanism claim.

OISST, AMSR2 and iQuam have different analysis, footprint, depth and acquisition characteristics. Shared reference calibration, analysis-based in situ quality control and unresolved input overlap limit independence. Neither its absence nor its magnitude has been established for the scored buoy records. Dependence can alter absolute errors or paired model differences; this audit cannot assign a direction or size to that effect. A full-file decoding audit verifies extraction but does not reduce these scientific dependencies. The spatial controls share the historical OISST input; the new regional ablations additionally use coarse past reanalysis. They do not close a heat budget: missing advection, entrainment, mixed-layer depth and SST feedback prevent causal attribution. A lack of added skill from coarse past reanalysis does not imply that atmospheric heat exchange is physically unimportant; it tests the chosen information and representation, without future atmospheric forcing. Neither state-of-the-art operational forcing-informed systems nor marine heatwave forecasts were evaluated. The later northern Eastern China Sea instrument check expands the observation support but remains narrower than full-basin or cross-regime validation. The block analysis assumes approximately stationary losses; pooling complete years improves seasonal exposure but does not prove stationarity under trend or observing-system changes.

The later climatology-assisted transfer sensitivity reduces raw regional-transfer penalties, but a one-parameter source anomaly-decay reference performs similarly at thirty days over 2023–2025, and training climatology alone is stronger in the partial 2026 destination sample. This bounds any claim that complexity explains the apparent transfer improvement. Destination seasonal/trend estimates and residual scales require local history; their use cannot establish data-free transfer. The daily decay coefficients describe this fitted statistical reference and are not independently identified mixed-layer relaxation times.

Spatial representation matters in the destination instrument comparison. A uniform regional increment preserves the origin spatial offsets, whereas grid anomaly decay allows them to relax toward separate local training cycles. The lower satellite and buoy errors of the grid reference limit any claim that regional normalization reveals transferable complex dynamics. The comparison does not isolate a physical relaxation mechanism: local seasonal and trend estimates, anomaly damping and observation support all contribute, and the regional decay coefficient is statistical. Future tests should retain these grid references and evaluate forecasts issued before new target observations become available.

## 6. Conclusions

The experiment establishes target-dependent results within a retrospective SST archive. Its one-day regional gain does not demonstrate operational skill because historical issue-time inputs were not reconstructed. The locked three-year spatial tree comparison supports a narrower improvement on sampled nighttime AMSR2 under the stated block-inference assumptions. Conversely, thirty-day destination instrument comparisons favour a fixed grid anomaly-decay reference. Buoy scores add point-support evidence, but analysis-reference QC and unresolved record-level input overlap prevent a statistically independent verification claim.

Matched-loss accounting explains how comparative scores change with verification source without identifying true SST. The accompanying audits distinguish stored-score agreement, forecast replay and refitting sensitivity. Re-estimating preprocessing changed nine heat/wind-tree cases, although retaining archived preprocessing recovered those models. None establishes a universal numerical error bound, full-basin generalization, a causal ocean mechanism or superiority to operational forecast systems.

## Acknowledgements

We acknowledge Remote Sensing Systems for AMSR2 data production, JAXA for source observations, and the NASA AMSR-E Science Team and Earth Science MEaSUREs Program for their support of the data programme. NOAA PSL supplied NCEP/NCAR Reanalysis 1 and OISST data, NOAA/NCEI provides the underlying SST collection, and NOAA/NESDIS/STAR supplies iQuam with contributions from its in situ data providers. Marine Regions supplied the geographical definitions. These acknowledgements refer to provider contributions and do not imply funding or endorsement of the present study.

## Data and code availability

NOAA OISST, NOAA PSL NCEP/NCAR Reanalysis 1, RSS AMSR2, NOAA iQuam and Marine Regions geographical definitions are publicly available from the providers cited below. Acquisition manifests, frozen protocols, original metrics, new spatial parameters, aggregate diagnostic tables, figure sources and analysis code are available in the [project repository](https://github.com/Joao-Ray/yellow-sea-sst-stochastic-modeling). Large provider files are referenced through acquisition URLs and checksums rather than represented as original measurements produced by this study. The accompanying supplementary information gives temporal boundaries, arithmetic choices and reproduction procedures. The 6 November 2026 audit additionally records per-model reproduction status, numerical sensitivity, input provenance and unresolved permissions. Code licensing does not confer redistribution rights for third-party data. Restricted or unresolved source files are excluded from the source-only review bundle; provider acquisition paths and checksums are retained. This manuscript is a research draft; authorship and submission declarations are maintained separately until confirmed by the responsible researchers.
