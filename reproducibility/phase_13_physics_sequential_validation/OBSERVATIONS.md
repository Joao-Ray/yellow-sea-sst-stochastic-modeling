# Independent measurement audit | 18 December 2026

**Status for each of Yellow, North, Kuroshio and California: pending.** The locked UTC year 2027 has not started. No eligible records have been acquired. There is no denominator for misclassification, correct selection, abstention, sensor costs or a cross-region association. Do not encode these quantities as zero. This audit is a metadata screen. No 2027 outcome was available or opened. No automated collection, campaign or producer agreement is in place.

## Discovery and exclusions

The accompanying [candidate register](candidates.csv) links the public metadata indexed for each lead. Searches covered KIOST Yellow Sea moorings, Cefas Dogger Bank cruises and the Copernicus Northwest Shelf archive, JAMSTEC KEO and KESS, Argo GDAC, and NOAA California NDBC sites. Sources were screened using catalogue descriptions and indexed station metadata. NDBC station pages could not be directly retrieved in the research browser. Indexed coordinates and deployment descriptions must be refreshed against station history for the observation date. Search results are leads, not an exhaustive regional inventory. No record-level timestamps, calibration certificates or exclusion logs were obtained.

* Yellow Sea Buoy in the 2007 KIOST report is east of the window. The global Copernicus in situ archive is a route to candidate IDs. Prior work's 209 platform-days were already inspected, with no documented exclusion. 
* The North Sea Copernicus near-real-time product describes QC-screened observations. Its coverage does not establish the presence of qualifying independent sensors. A historical Cefas cruise cannot satisfy the time gate.
* KEO lies outside the Kuroshio box. The cited historical profiler location lies inside but cannot supply 2027 evidence. GDAC technical metadata, pressure, QC and error fields are useful for screening new profiles. Near-surface depth, observation time and external independence must be established individually.
* Two California stations have indexed 1.5 m sensor depths. At their nominal locations even the closest native OISST centres exceed 10 km. This is a feasibility warning. Recompute with per-observation GPS and wet-cell masks, especially for 46042. Station 46012 has a different vertical datum and depth description. A station name cannot establish a fixed instrument identity across deployments.

### Reproduce nominal distances

The [NOAA grid specification](https://psl.noaa.gov/data/gridded/data.noaa.oisst.v2.highres.html) places centres at 0.125 degrees modulo 0.25. Nearest grid-point distances below omit land filtering and therefore give lower bounds at nominal positions.

```python
import math as m, csv
for r in csv.DictReader(open('candidates.csv')):
    if r['nominal_nearest_km']=='NA': continue
    a,b=map(float,(r['lat_degN'],r['lon_degE']))
    x,y=[.125+.25*round((v-.125)*4) for v in (a,b)]
    z=m.sin(m.radians(x-a)/2)**2+m.cos(m.radians(a))*m.cos(m.radians(x))*m.sin(m.radians(y-b)/2)**2
    assert abs(12742*m.asin(m.sqrt(z))-float(r['nominal_nearest_km']))<.0005
```

## Conditions before opening field outcomes

[NOAA OISST metadata](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC01606) identify buoy, ship and Argo inputs. Source overlap is possible. Inclusion of a particular record is unknown. Require record-level producer ingest and bias-correction manifests or a documented withheld deployment inaccessible to those pipelines. Match platform aliases across GTS, WMO, serial numbers, project archives and model inputs. Distinct download services and delayed file dates cannot establish exclusion. Obtain time-specific calibration, drift limits, depth relative to waterline and UTC QC histories. The [NDBC accuracy table](https://www.ndbc.noaa.gov/faq/rsa.shtml) gives payload specifications only. Never substitute resolution or a generic accuracy for a traceable error bound.

For each forecast issue preserve a signed or independently timestamped receipt for both lagged fields, version, grid, hash and release time. The lag-30 daily field can be unavailable at issue. Missing issue evidence excludes that pair even when a later analysis exists. For a measurement error bound e_i and nonnegative weights w_i propagate the conservative contrast radius sum_i 2 w_i |a_i-f_i| e_i. Position, depth, representativeness and shared errors also need support if extending from instrument readings to a grid target. Keep reference measurements sealed from design and stopping. Lock actual action prices, allowable stations, tie-breaking for alias duplicates, stratification depth pairs and uncertainty procedures in an addendum before unblinding. No product can fill a missing reference.
