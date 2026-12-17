# Phase 10A data release

Native GLORYS12 monthly arrays (temperature, practical salinity, velocity and
mixed-layer depth), ETOPO1 elevations, and HYCOM GOFS 3.1 geospatial subsets
were downloaded from the public providers. Per-URL SHA-256 digests and masked
public-store responses are in the adjacent JSON files. GLORYS sea surface
fields refer to the native 0.494 m level. HYCOM native spacing in these
subsets is about 0.08° longitude by 0.04° latitude. The restored North Sea
field joins two adjacent native longitude queries across 0°.

The 2023 NOAA OISST training subset matches the SHA-256 in Phase 7's signed
rehearsal manifest. The rank-5 example replays the inherited 24 sites and
predictions exactly within floating point round-off. The rank-20 example is
estimated anew from its 24 virtual observations. The numerical Gaussian
stress grid reports exact finite-sample operating characteristics for the
specified scalar model. The two HYCOM path-0 feasible boxes and contrast
intervals were replayed from archived daily fields and error seeds. Virtual
paths and reference calibration are simulated.

The matched catalogue budget experiment uses the Phase 10 code design, seed
and budget, the released 2023 OISST subset, and the Phase 6A archived forecasts.
Because the original private Phase 10 frozen forecast cache is unavailable,
it is a separate archive-input replay. Paired Gaussian outcomes are close
to those in Phase 10. The raw shifted and paired sign outcomes differ.
The signed differences at budget 32 are preserved in
catalogue_baseline_check.csv. Neither result series replaces the other.

Copernicus products are generated using E.U. Copernicus Marine Service
information. Natural Earth coastlines are public-domain derivatives clipped
to the declared geographic bounds. Raw model grids were not upsampled.
