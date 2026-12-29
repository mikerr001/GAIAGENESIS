# ATP3 UFS-2 Analysis Contract v0.1

**Dataset:** Unified Field Study 2 (UFS-2), OpenEI submission 689  
**Organism:** *Nannochloropsis oceanica* KA32  
**Experiment window:** April–May 2014  
**License:** CC BY 4.0 (provider catalogue)  
**Evidence class:** outdoor open-pond process analogue  
**Current status:** SPECIFIED_NOT_RETRIEVED

## 1. Purpose

Use UFS-2 to test whether GAIAGENESIS can reconstruct algae cultivation and harvest state from heterogeneous field data, quantify cross-site productivity variation, and audit provider-reported nutrient-use indicators. This dataset does not validate a submerged flat-panel photobioreactor, underwater buoyancy system, or target cyanobacterial strain.

## 2. Source inventory

OpenEI submission 689 reports 14 downloadable files (7 CSVs + 7 definition PDFs), 17.15 MB total. Data.gov lists 19 catalogue entries because it also includes reference resources. Use the OpenEI file inventory for retrieval.

| Logical input | File | Essential variables (provider description) |
|---|---|---|
| Operation/harvest summary | `summary.combined.apr032014.ka32.csv` | Date, strain, batch, source ID, pond treatment/depth, harvest number/interval/volume/amount/AFDW, crash flag, operator comments, pH, salinity, temperature, N/P concentration, molar N:P, sample/tracking IDs, dry-weight and AFDW algae concentration, ash, OD680/OD750, provider-derived N/P and productivity metrics |
| Harvest events | `harvestdata.apr032014.ka32.csv` | Date, strain, batch, source ID, treatment/depth, harvest number, interval, volume, amount, AFDW, crash flag |
| Biomass composition | `atp3ufs2composition.csv` | Lipid, protein, carbohydrate as % of ash-free dry weight |
| Complete instrumentation | `instrumentation.apr032014.ka32.csv` | pH, ORP, water temperature, conductivity, DO concentration/saturation, salinity, PAR |
| Daily instrumentation | `instrumentation.daily.apr032014.ka32.csv` | Daily averages of process channels |
| Complete weather | `weather.apr032014.ka32.csv` | Air temperature, RH, global light intensity, precipitation, wind speed/direction |
| Daily weather | `weather.daily.apr032014.ka32.csv` | Daily weather aggregates |
| Definitions | 7 PDFs | Variable definitions, units, methods and field interpretation |

Provider metadata says the composition table averages technical replicates and omits some observations due to QC failures or collection errors. It also states that PAR was connected to only one pond. These limitations must appear in every derived coverage report.

## 3. Evidence hierarchy

Every derived field must be tagged as one of:

- **SOURCE_MEASURED:** directly measured in a provider file.
- **SOURCE_REPORTED_DERIVED:** calculated by the provider (e.g., total N/P supplied/utilized, efficiency/demand, photosynthetic biomass per PAR/global light energy).
- **GAIAGENESIS_RECOMPUTED:** independently recalculated from source-measured inputs with a documented equation and complete required terms.
- **UNIDENTIFIABLE:** required inputs or experimental hierarchy are absent.
- **NOT_APPLICABLE:** the quantity is outside the experimental scope.

Never promote SOURCE_REPORTED_DERIVED to GAIAGENESIS_RECOMPUTED without independently reconstructing every term.

## 4. Join and hierarchy rules

1. Preserve original columns and filenames.
2. Parse stable source identifiers before joins: site/testbed, pond, strain, batch, source ID, treatment, date, harvest number, sample ID and tracking ID.
3. Never join by row order or nearest timestamp without a predeclared tolerance and a measured sampling cadence.
4. Keep harvest-event rows separate from daily summary rows.
5. Composition values averaged over technical replicates must not be expanded into synthetic replicates.
6. Preserve pond crash flags and operator comments as explicit events/covariates; do not delete crash periods as inconvenient outliers.
7. Treat daily averaged weather/instrumentation as aggregates; do not upsample them and imply higher-frequency observations.
8. PAR coverage is pond-limited; model missing pond PAR as missing, not as a copied measurement.

## 5. Permitted first-pass outputs

### 5.1 Harvested biomass

Where the source definitions confirm compatible bases:

`harvested_AFDW_g = harvest_volume_L × AFDW_g_L^{-1}`

This is a consistency calculation, not automatically a net productivity estimate. Confirm whether AFDW concentration is the culture concentration at harvest and whether the volume is the actual removed volume. Compare with provider amount harvested only after resolving wet/dry/AFDW basis.

Report:
- harvest-event count and unique pond/batch count;
- missingness in volume, AFDW, amount, event interval and crash flag;
- reconstructed versus reported mass residuals;
- event-to-event interval distribution;
- AFDW harvested per pond and per elapsed day where the observation window and harvest definition permit;
- uncertainty from measurement precision and basis ambiguity.

### 5.2 Biomass composition

For each valid sample, retain lipid/protein/carbohydrate percentages on AFDW basis. Test whether components sum plausibly, but do not force closure to 100% because ash-free biomass includes other components and the analytical definitions may differ.

Report sample counts, missingness, range, between-site variation and whether the composition samples can be linked to harvest events. Do not claim nutrient uptake from protein percentage alone.

### 5.3 Process and weather context

Summarize DO, pH, ORP, conductivity, salinity, temperature, PAR and weather by pond/site and time. Assess sampling cadence, gaps, sensor drift, units and cross-sensor consistency. Do not infer gas-transfer coefficients from DO concentration alone. Do not use global light intensity as PAR without a validated conversion.

## 6. Nutrient accounting — strict identifiability gate

For nutrient (j), a control-volume balance is:

`ΔM_j = M_{j,added} + M_{j,inflow} - M_{j,outflow} - M_{j,harvest} - M_{j,sampling} - M_{j,other_loss}`

Net biological assimilation is not necessarily equal to disappearance from the dissolved pool. Precipitation, adsorption, volatilization (especially ammonia), microbial transformation, dilution and sampling can contribute.

A GAIAGENESIS-recomputed nutrient balance is allowed only if all relevant terms are measured or bounded with defensible uncertainty:
- dosing/addition concentrations and volumes with timestamps;
- pond volume or geometry and water-level changes;
- inflow, dilution, overflow, evaporation/rainfall and withdrawals;
- nutrient concentrations at corresponding times;
- harvest and sample removal;
- relevant non-biological loss terms or an explicit residual category.

The provider summary lists calculated total N/P supplied, utilized, efficiency and demand. Until the primary dosing/volume/withdrawal records and definitions are recovered and the calculation reproduced, these remain SOURCE_REPORTED_DERIVED. If the source files do not contain the required inputs, mark independent uptake as UNIDENTIFIABLE.

## 7. Carbon and oxygen boundaries

- Lipid/protein/carbohydrate percentages are not elemental carbon measurements. Do not calculate total biomass carbon without validated composition factors or CHN measurements.
- DO concentration is a state measurement, not oxygen production or gas-transfer flux.
- O2 evolution requires a calibrated mass-transfer/closed-system method, gas flow or a defensible dynamic balance with volume, saturation, temperature, pressure and transfer coefficients.
- No CO2 fixation rate can be inferred from OD, pH, DO, biomass concentration or composition alone.

## 8. Validation design

Primary generalization question: can the same descriptive/empirical model predict an unseen ATP3 site/pond under this field protocol?

- Hold out complete sites/testbeds where sample count permits; otherwise use leave-one-pond/batch-out with clear limits.
- Never random-split time rows from the same pond into train and test.
- Keep a second temporal block holdout if the event count supports it.
- Report MAE, RMSE, bias, prediction interval coverage, residual autocorrelation and site-level error spread.
- Compare against a persistence/seasonal baseline and a pooled mean baseline.
- Bootstrap at the independent pond/site level, not row level.
- Report parameter identifiability, covariance/collinearity and sensitivity to missingness.
- If independent site count is too small, do descriptive analysis only; do not label it validation.

## 9. Acceptance criteria

An analysis receipt is accepted only when it contains:

1. exact commit SHA and software environment;
2. source URL, provider version, retrieval time, file byte counts, SHA-256 and license;
3. schema/data dictionary with units and time basis;
4. sample hierarchy and unique experimental-unit counts;
5. join audit (matched, unmatched, duplicate counts);
6. variable-level missingness and QC decisions;
7. biomass reconciliation residuals and uncertainty;
8. explicit measured vs provider-derived vs recomputed labels;
9. held-out site/pond metrics where feasible;
10. explicit list of outputs prohibited from promotion.

**Promotion rule:** successful import and tests can promote the adapter to TESTED. Only evidence-specific analysis can promote a dataset-derived module to CALIBRATED. VALIDATED requires independent data not used for fitting. UFS-2 alone cannot validate underwater PBR geometry or target-strain biology.
