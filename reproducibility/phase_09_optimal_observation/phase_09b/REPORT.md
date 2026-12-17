# Phase 9B experimental checkpoint

The GitHub baseline is 85b560df2f67a6479ccc4efa99bc545a19a63f38. Phase 9 tables were preserved. Run from this directory using PHASE9_CACHE=/path/to/work python run.py with NumPy, pandas and SciPy. Input digests are in run.log. All costs are point reveal counts.

## 365-day replay diagnosis

At practical margin 0.10 °C², 325 reveals are insufficient on every 2025 date even when an oracle chooses coordinates using the entire held-out field. Of 365 dates, 325 have a full archive effect beyond the margin. Their oracle costs range from 327 to 647 with median 564. The remaining 40 cannot deliver a practical winner even at complete observation.

A seasonal cell envelope based on 2023 monthly median/MAD and 2024 monthly calibrated daily maxima yields 4.309 °C² average width at 325 reveals against 9.970 under the original physical box. It certifies seven dates, all matching the exact OISST practical class. The envelope contains the complete 2025 field on 343 of 365 dates. It fails its nominal 95% empirical target and the daily maxima are temporally dependent. This retrospective result supplies no independent demonstration of coverage and does not justify using the envelope for operational decisions.

## GLORYS12 reanalysis reference experiment

Twelve 2025 monthly means on the native GLORYS12 SST lattice provide virtual point readings. Both strategies share 651 reference points matched to frozen EOF–AR and ExtraTrees verification grid centers within 10 km and the same simulated Gaussian error tapes, with 5,000 draws per month and scenario. Fixed forecast values from the 15th are compared against the mapped monthly reference. The temporal mismatch is deliberate and confines interpretation to a controlled decision experiment. This is a reanalysis-reference point-sensor experiment. A dynamic multi-instrument OSSE and in-situ validation require additional data.

The Gaussian radius uses a two-sided Bonferroni marginal quantile over the entire fixed catalogue. Arbitrary adaptive subsets inherit simultaneous validity if the stated marginal error law holds. A shift of +1.5 °C deliberately violates that law. Both strategies always abstained at 49 and 325 measurements. At all 651, mean correct practical declarations were 3.43% under nominal noise and mean empirical coverage was 100% over the simulated draws. With the shift, coverage fell to 86.65%, and 1.67% of all draws declared a false practical winner. These are month-weighted descriptive summaries. The 12 correlated monthly reference fields are not independent ocean realizations.

## Outstanding validation

The finite-catalogue theorem controls risk only inside the assumed model class or under an externally justified transcript distance. This checkpoint does not validate the proposed catalogue or solve the adaptive policy optimization. An independent dataset requires at least three distinct platforms and 30 dates with timestamp, release time, deployment location and depth, temperature QC, uncertainty and confirmation of exclusion from each verification product. Candidate sources include S-ORS, western Korea CTD cruises, Argo GDAC and NDBC. No external contact was made. Dynamic multi-platform OSSE, new regional holdouts, plots, paper and review remain outstanding.
