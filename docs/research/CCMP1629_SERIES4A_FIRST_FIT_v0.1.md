# CCMP1629 Series 4A first empirical growth-response fit v0.1

## Source and experimental design

Six BCO-DMO Series 4A raw tables have been retrieved, checksum-verified and committed under `data/raw/research/`. The six records are CC BY 4.0 and concern *Synechococcus elongatus* CCMP1629. The original raw files are not modified.

The cell abundance/size table (BCO-DMO 807327; DOI 10.26008/1912/bco-dmo.807327.1) contains 517 rows. The first fit uses the experimental-phase culture tubes only:
- 410 or 1000 ppm CO2;
- 20, 28, 36 or 44 °C;
- SOI/OI/EI irradiance levels of 50/230/600 µmol photons m-2 s-1;
- 12-hour light / 12-hour dark photoperiod;
- tube-level cell concentration measured on experimental days 0, 1, 2 and 3.

The dataset protocol describes 85 mL tubes, a three-day experimental phase after acclimation, and sampling five hours into the light cycle. The fit therefore describes this experiment's specific protocol and factor levels, not an arbitrary photobioreactor.

Sources:
- Cell abundance and size: https://www.bco-dmo.org/dataset/807327
- Chlorophyll, POC and PON: https://www.bco-dmo.org/dataset/807402
- Nitrate and phosphate: https://www.bco-dmo.org/dataset/807026
- Dissolved inorganic carbon: https://www.bco-dmo.org/dataset/807010
- pH: https://www.bco-dmo.org/dataset/806998
- Raw photophysiology fluorescence: https://www.bco-dmo.org/dataset/808174

## Data admission and integrity

The six original files are committed under `data/raw/research/`. Their SHA-256 values, source DOIs, CC BY 4.0 licence, file sizes, source URLs and retrieval timestamp are recorded in:
- `data/raw/research/retrieval_manifest.json`
- `data/research_source_registry.json`

The quality report is `data/processed/research/bcodmo-series4a/series4a_quality_report.json`. It reports row counts, columns, missing-value counts and exact duplicate counts. It does not impute missing values or remove duplicates. In particular, the raw fluorescence table contains three exact duplicate rows and several stock/media records with non-applicable tube/treatment fields; these are preserved in the raw archive.

## Derived growth-rate observations

The analysis selects records where:
- `Phase == Experiment`;
- `Tube` is T1 through T8;
- `Irradiance` is SOI, OI or EI;
- there is exactly one positive cell-concentration observation for each day 0, 1, 2 and 3.

The BCO-DMO table also contains non-culture Media and Stock rows. These are not biological tube replicates and are excluded from the growth-rate calculation, but remain in the raw archive and quality report.

For each tube, apparent specific growth rate is the ordinary least-squares slope of `ln(cell concentration)` against elapsed experimental day:

[
\mu_{app}=\operatorname{slope}\left(\ln X(t),t\right),\quad t\in\{0,1,2,3\}
]

This produces 64 tube trajectories. The per-tube derived records, including log-linear R-squared and holdout membership, are stored in `ccmp1629_tube_growth_rates.csv`.

## Empirical response model

Model ID: `CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1`

The first model is a categorical additive treatment-response surface with 7 fitted coefficients. The reference condition is 410 ppm CO2, 20 °C and SOI irradiance (50 µmol photons m-2 s-1). It adds separate offsets for 28/36/44 °C, OI/EI irradiance and 1000 ppm CO2.

| Parameter | Fitted value | Unit / meaning |
|---|---:|---|
| Intercept | 0.372762 | day-1, reference condition |
| 28 °C offset | +0.122106 | day-1 |
| 36 °C offset | +0.087496 | day-1 |
| 44 °C offset | +0.022194 | day-1 |
| OI offset (230) | +0.449552 | day-1 |
| EI offset (600) | +0.387486 | day-1 |
| 1000 ppm CO2 offset | -0.040008 | day-1 |

Calibration used 40 tube trajectories. The deterministic holdout uses 24 other tube trajectories: T1 for SOI, T4 for OI and T6 for EI within each CO2/temperature treatment. All 24 treatment combinations remain represented in the calibration partition.

| Partition | n | MAE (day-1) | RMSE (day-1) | R-squared |
|---|---:|---:|---:|---:|
| Calibration | 40 | 0.205543 | 0.265499 | 0.380558 |
| Internal tube holdout | 24 | 0.195225 | 0.232180 | 0.125336 |

The finite-difference local Jacobian rank is 7/7. This is a local numerical sensitivity diagnostic, not proof of practical identifiability. The holdout is from the same experimental campaign; it is not independent experiment validation.

The full fitted result and all predictions/residuals are stored in `ccmp1629_empirical_growth_fit.json`.

## LC3 photophysiology reconstruction

The raw fluorescence table (BCO-DMO 808174) contains 256 complete 51-point sample curves for the measured acclimation/experiment days and tubes. The BCO-DMO methods specify the seven LC3 actinic phases (10, 20, 50, 100, 300, 500 and 1000 µmol photons m-2 s-1), each lasting 60 seconds, and identify the initial dark-adapted F0/Fm and the light-adapted Ft/Fm_Ln observations. The official PSI AquaPen manual defines:

[
QY_{max}=\frac{F_m-F_0}{F_m},\qquad
QY_{Ln}=\frac{F_{m,Ln}-F_{t,Ln}}{F_{m,Ln}}
]

The parser reconstructs each 51-point curve as F0, Fm, then seven groups of six within-phase Ft observations followed by the light-adapted Fm_Ln pulse. It uses the final Ft observation in each 60-second phase and its immediately following Fm_Ln pulse.

### Derived LC3 record summary

| Quantity | Result |
|---|---:|
| Complete curves | 256 |
| Per-light-phase QY records | 1,792 |
| Treatment × sample-day × actinic-light group summaries | 672 |
| QYmax range | 0.03853–0.36595 |
| Mean QYmax | 0.23103 |
| QY_Ln range | -0.08501–0.36820 |
| Negative QY_Ln records | 7 |

All negative values are retained and flagged. No electron transport rate (ETR), absolute photosynthesis rate, oxygen evolution or carbon fixation is calculated because the required absorptance and instrument calibration are not available in these tables. The derived LC3 records are in `ccmp1629_lc3_quantum_yields.csv`; the 672 treatment-stratified mean/SD summaries are in `ccmp1629_lc3_group_response.csv`; the summary is in `ccmp1629_lc3_summary.json`.

Sources:
- BCO-DMO LC3 method and raw data: https://www.bco-dmo.org/dataset/808174
- PSI AquaPen manual, LC protocols and QY equations: https://psi.cz/support/downloads/hd001/ap001/AquaPen_manual_2023-07.pdf

## Model status and integration

The growth-response fit and LC3 quantum-yield reconstruction are executable through a registered model adapter and can be run through the same bounded subprocess interface used by the other models:

```bash
gaiagenesis run-model CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1 configs/research/ccmp1629_series4a_model_request.json
```

The model is registered as `TESTED` software with `ARCH_EXPLORE` execution profile. The fit output deliberately leaves `maturity_assignment = NONE`. It is a first empirical calibration candidate, not a validated physiological model.

## Next model-development increment

1. Compare the reconstructed LC3 sequence and treatment-stratified response curves against the original FluorPen export and protocol records; preserve raw-to-derived transformations.
2. Reconcile nutrient, DIC, pH, POC/PON and cell-abundance records by treatment/tube/phase/day keys, respecting aggregated tube records and media samples.
3. Add response equations only for variables with measured support; no oxygen-production or crop nutrient flux is inferred from cell abundance or fluorescence.
4. Evaluate a nonlinear temperature/light response against the same fixed holdout and compare its complexity and residual structure to this additive baseline.
5. Obtain a separate CCMP1629 experiment for external validation before any scientific maturity promotion.
6. Keep PCC 7942 separate until species-specific measured data are obtained.
