# Memory Characteristics and Predictability of Sea Surface Temperature Anomalies in the Yellow and Bohai Seas

Research draft for supervisor review • Journal of Ocean University of China

## Abstract

The persistence of sea surface temperature anomalies can make a region relatively easy to forecast while leaving little room for improvement over a persistence forecast. We investigated these two properties in the Yellow and Bohai Seas using daily NOAA optimum interpolation sea surface temperature from 1982 to 2025. We defined memory as the first lag at which the correlation between detrended anomalies on starting days and subsequent days fell to or below the inverse of the base of natural logarithms. For the basin mean, winter starting days yielded a memory of 79 days, compared with 23 days for summer starting days. Removing only the seasonal cycle extended the summer estimate to 63 days. Spatial averaging also mattered. The median summer memory across individual grid cells was 15 days. We then fitted models using earlier years and evaluated forecasts at eight leads from one to thirty days during 2016–2025. A model using seven daily lags reduced basin mean root mean square error by 10.7% at one day and 4.7% at seven days relative to anomaly persistence. Across grid cells, the rank correlation between previous memory and subsequent seven-day persistence forecast anomaly correlation changed sign between years. It was positive in five years and negative in five. Persistence outperformed a linear spatial model on sampled descending satellite passes but underperformed it on nighttime in situ samples at thirty days. These results suggest that a seasonal contrast in basin memory can coexist with substantial uncertainty about which locations will be predictable in a particular year. A single decay time therefore provides limited guidance for selecting a local forecast model. All forecasts used retrospective analysis fields, and real-time performance remains untested.

**Keywords**  Yellow Sea, Bohai Sea, sea surface temperature, anomaly persistence, stochastic processes, hindcast skill

## 1 Introduction

When a warm anomaly appears on a shallow shelf, two practical questions arise. How much of the anomaly will persist? Can a model use the recent evolution of temperature to improve on simply carrying that anomaly forward? A change in the answer to the first question does not determine the answer to the second.

Stochastic mixed-layer models provide a physical motivation for examining persistence (Alexander and Penland, 1996). Regional work on water masses and stratification motivates seasonal analysis of the Yellow Sea (Quan et al., 2013, Liu et al., 2024). Local variations in atmospheric forcing, exchanges across the mixed-layer base and horizontal transport could each change temperature persistence. The available data resolve their combined temperature signature more directly than their individual contributions.

We examine the seasonal contrast, its sensitivity to trend removal and averaging, and the geographical consistency of a forecast implication. We ask whether grid cells with longer memory in earlier years subsequently show higher seven-day anomaly correlation or larger error reductions over persistence. These are retrospective tests of a proposed relationship.

## 2 Data and methods

### 2.1 Observations and regions

We obtained annual daily NOAA OISST subsets from NOAA PSL for 1982–2025 (Huang et al., 2021). The 0.25° analysis provides 16,071 days at 651 wet grid centers within Marine Regions IHO polygon 4303. We normalized cosine-latitude weights within each region. Figure 1 locates the shelf sample. We used an operational division west of the line at longitude 121.15 − 0.2(latitude − 38.5) for latitudes at least 37.5° N to represent the Bohai Sea. We divided the remaining cells at 37° N. These masks contain 99, 196 and 356 cells in the Bohai, northern Yellow and southern Yellow regions. The lines approximate geographic divisions and do not follow hydrographic fronts.

We flagged reported ice values at least 0.15 on the observed fractional scale. We used all SST values for the primary analysis. For sensitivity we removed a pair if any cell in its region was flagged at either endpoint. Undocumented ice values remained unflagged. This screen changes the dates represented at each lag.

### 2.2 Persistence and uncertainty

We regressed each series on an intercept, linear time and six pairs of annual sine and cosine functions using a 365.2425-day year. For descriptive analysis we fitted the entire record and compared estimates without a linear trend and with three harmonic pairs. We also fitted two separate 22-year periods. We calculated the correlation of daily residuals for each lag using starting dates in December–February, March–May, June–August or September–November. End dates can fall in the following season. We preserved calendar gaps across years.

We recorded the first lag with correlation at most 1/e, approximately 0.368, searching to 180 days for regional series and 90 days for cells. Noncrossings were censored. We repeated the basin winter minus summer comparison using 1,000 circular resamples of consecutive three- or five-year blocks of starting years. Within each resample we recomputed correlations from paired moments and retained the same years for both seasons. Intervals describe sampling variation conditional on preprocessing.

For comparison, a stationary Ornstein–Uhlenbeck process sampled daily implies lag-one correlation r and decay time −1/log(r) days when 0 < r < 1. We checked lag-one correlations of the one-step residuals. We did not assign the inferred rate to a particular physical flux.

### 2.3 Forecast design

For each verification year from 2016 through 2025 we used data from 1982 up to but excluding the date 30 days before January 1 of the target year. This fixes all fits before the earliest origin. Forecasts at leads of 1, 3, 5, 7, 10, 15, 20 and 30 days use records available by nominal analysis date. Earlier development had used 2017–2025 verification years. Final OISST analyses may incorporate observations unavailable in real time.

We compared the fitted seasonal cycle plus trend, raw persistence, anomaly persistence (AP), geometric anomaly decay, a direct autoregression using seven daily values (AR7) and ridge regression using fourteen values with penalty 50. Two spatial models used twelve empirical orthogonal functions fitted to training anomalies. The first predicted each component with its own lead-specific linear coefficient (EOF–AR). The second used 48 randomized trees to predict future scores from current scores, scores one and seven days earlier, and the annual phase. We averaged reconstructed fields for regional evaluation. Regional AR7 and ridge models predict regional anomalies directly. These are distinct model configurations with different inputs.

We computed root mean square error (RMSE), mean absolute error, signed bias and anomaly correlation (ACC) across target dates. Percentage gain equals 100 times one minus model RMSE divided by AP RMSE. We treated a crossing below ACC 0.5 as a descriptive benchmark, with additional cutoffs of 0.4 and 0.6. For every verification year we recomputed all-season memory from 1982 to the fit cutoff at each cell using the 90-day search. All 651 cells crossed in each training period. We paired each value with that cell’s target-year seven-day AP correlation or its percentage RMSE reduction from AP to EOF–AR. We calculated Spearman correlations across grid cells separately by year. We also grouped cells into 1° and 2° boxes before computing ranks. No independent-cell significance test was used.

## 3 Spatial and temporal variability

Annual basin means increased by 0.255 °C per decade. A five-year circular residual block resampling of annual means gave a 95% interval of 0.118–0.402 °C per decade. The estimated trend varied from 0.187 °C per decade in the northern Yellow Sea to 0.364 in the Bohai region. Basin anomaly standard deviation was 0.71 °C in winter and 0.91 °C in summer (Fig. 2). A seasonal difference in error magnitude can therefore arise even when correlation is comparable.

## 4 Seasonal memory

Memory of the basin average was 79, 33, 23 and 40 days for winter, spring, summer and autumn starting dates (Fig. 3). The winter minus summer contrast was 56 days, with a five-year block percentile interval of 13–88 days. The early and late halves gave winter estimates of 70 and 75 days, and summer estimates of 15 and 25 days. Without trend removal, full-period winter and summer estimates increased to 103 and 63 days.

The Bohai, northern Yellow and southern Yellow series yielded summer estimates of 14, 15 and 23 days (Fig. 4). The median individual cell crossed the threshold at 15 days in summer and 50 days in winter. After ice screening the Bohai winter estimate fell from 69 to 47 days while the northern Yellow estimate rose from 53 to 78 days. These changes do not isolate an ice effect.

A one-day decay coefficient implied winter and summer basin times of 52.3 and 29.7 days. Residual lag-one correlations of 0.34 and 0.41 indicate substantial structure beyond a single exponential decay.

## 5 Predictability in subsequent years

At one day AR7 reduced basin RMSE from 0.173 to 0.154 °C. At seven days the reduction was from 0.586 to 0.558 °C. AR7 beat AP at seven days in eight years, with gains of −6.91% in 2024 and −0.28% in 2025 (Supplement S6). At thirty days ridge regression lowered error from 0.909 to 0.784 °C but retained a bias of −0.223 °C. Trees gave 0.255 °C at one day, worse than AP (Fig. 5). At seven days AR7 had RMSE of 0.378 °C in winter and 0.743 °C in summer. Seasonal forecast errors are grouped by verification date, whereas the memory calculation uses starting dates.

AR7 ACC declined from 0.982 at one day to 0.572 at fifteen days and 0.497 at twenty days. The last tested lead above 0.5 before the first drop was fifteen days. Changing the cutoff to 0.6 reduced this lead to ten days. At thirty days ACC was 0.39995, too close to 0.4 to support a robust boundary.

Across cells the yearly relation between prior memory and seven-day AP correlation ranged from −0.209 to 0.542 with a median of −0.020 (Fig. 6). The median rose to 0.084 and 0.223 in 1° and 2° boxes. These coarser results show that aggregation can alter the apparent strength of the relationship. For seven-day EOF–AR gain the grid-level median was −0.112, with negative associations in nine years. High persistence can leave little error for a replacement model to remove.

## 6 Discussion

### 6.1 Physical interpretation

A thicker mixed layer can reduce the temperature response to a given surface heat input. Our evidence is indirect. We mapped NCEP/NCAR Reanalysis 1 daily surface fluxes to the nearest grid points for 2015–2024. We combined downward minus upward shortwave and longwave fluxes and subtracted latent and sensible heat loss. We removed seasonality and trend from this flux proxy. Its correlation with the following one-day change in basin temperature anomaly ranged from 0.02 in spring to 0.43 in autumn (Fig. 7). The coarse atmospheric grid includes coastal representation errors.

Across cells with positive ETOPO1 median depths the rank correlation of depth with summer memory was 0.051. The corresponding comparison with one August 2024 GLORYS mixed-layer field was −0.297. A single month cannot explain four decades of variability. Attribution to the Yellow Sea Cold Water Mass would require concurrent profiles, currents, heat storage and mixing estimates.

### 6.2 External checks

We sampled RSS AMSR2 version 8.2 on the fifteenth of each month in 2023–2025, excluded land, coast, ice and missing flags, and required at least 20 cells per pass. We matched quality-level-five iQuam observations in January, April, July and October 2024 to cells within 15 km, averaged within cell and day by day/night class, and averaged area-weighted daily squared errors before taking square roots. Further filters are in the supplement.

At thirty days EOF–AR gave 2.300 °C against 2.182 °C for AP over 32 descending satellite dates. In the 123 sampled nighttime in situ dates, the corresponding values were 1.376 and 1.631 °C (Fig. 8). The data sources differ in location, sampling time, representativeness and potential shared inputs with OISST. These comparisons cannot assign the reversal to product choice alone or establish fully independent skill.

## 7 Conclusions

The winter–summer contrast persisted under two historical splits, although the numerical time scales depended on detrending and aggregation. Longer local memory in the training period did not reliably identify grid cells with high subsequent seven-day forecast correlation. Forecast gains should be evaluated directly at the intended lead, spatial support and season. A prospective test using archived real-time inputs remains necessary.

## Data availability

NOAA PSL annual subsets, Marine Regions, RSS and NOAA iQuam inputs are identified in the accompanying manifests. Public code and derived tables are on the research/phase-23-sst-memory-predictability branch of Joao-Ray/yellow-sea-sst-stochastic-modeling. No new field observations were collected.

## References

Alexander, Michael A., Penland, Cecile. 1996. Variability in a Mixed Layer Ocean Model Driven by Stochastic Atmospheric Forcing. Journal of Climate, 9(10), 2424-2442. doi 10.1175/1520-0442(1996)009<2424:viamlo>2.0.co;2

Huang, Boyin, Liu, Chunying, Banzon, Viva, Freeman, Eric, Graham, Garrett, Hankins, Bill, Smith, Tom, Zhang, Huai-Min. 2021. Improvements of the Daily Optimum Interpolation Sea Surface Temperature (DOISST) Version 2.1. Journal of Climate, 34(8), 2923-2939. doi 10.1175/jcli-d-20-0166.1

Liu, Xingchuan, Yu, Fei, Chen, Zifei, Si, Guangcheng, Nan, Feng, Wang, Jianfeng, Ren, Qiang, Hu, Yibo. 2024. The Critical Role of Thermal Stratification Associated With the Yellow Sea Cold Water Mass in Modulating Winter Sea Surface Temperature. Journal of Geophysical Research: Oceans, 129(2), e2023JC020373. doi 10.1029/2023jc020373

Quan, Qi, Mao, Xinyan, Yang, Xiaodan, Hu, Yingying, Zhang, Haiyan, Jiang, Wensheng. 2013. Seasonal variations of several main water masses in the southern Yellow Sea and East China Sea in 2011. Journal of Ocean University of China, 12(4), 524-536. doi 10.1007/s11802-013-2198-5



\newpage

![Sampling grid and ETOPO1 median depth. Five cells with nonpositive depth estimates are omitted from the depth shading.](../figures/Fig1.pdf)


\newpage

![Seasonal standard deviation of detrended regional temperature anomalies. Each bar uses a regional average before calculating variability.](../figures/Fig2.pdf)


\newpage

![Basin mean anomaly correlation by starting season. The dotted line marks 1/e. Pairs can cross seasons.](../figures/Fig3.pdf)


\newpage

![First 1/e crossing at each cell for summer starting dates. Estimates use 1982–2025 daily anomalies.](../figures/Fig4.pdf)


\newpage

![Basin mean forecast error over 3,653 target days. AP carries the origin anomaly forward. AR7 uses seven daily values.](../figures/Fig5.pdf)


\newpage

![Annual Spearman correlation across 651 cells between training memory and seven-day AP correlation or EOF–AR gain relative to AP.](../figures/Fig6.pdf)


\newpage

![Correlation of the daily surface heat flux anomaly with the next one-day temperature anomaly increment during 2015–2024.](../figures/Fig7.pdf)


\newpage

![Thirty-day errors using 31 ascending and 32 descending AMSR2 dates and 123 dates per iQuam class. The two sources sample different locations and dates.](../figures/Fig8.pdf)
