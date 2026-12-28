# Experimental Dataset Admission and Calibration Plan v0.1

Status: candidate-source review. No dataset in this document has yet been ingested, quality-controlled or accepted as calibration evidence. Add dataset-specific records to the evidence registry only after the original files, metadata, licence and checksums are captured.

## Candidate datasets

| Dataset | Organism | Data and design | Potential use | Restrictions |
|---|---|---|---|---|
| BCO-DMO 811093 | Synechococcus elongatus clone CCMP1629 | 48 steady states across temperature (20–45 °C), CO2 partial pressure (400/1000 ppm), irradiance (50/300 µmol photons m-2 s-1), and nitrate-limited/nutrient-replete conditions. Reports growth, photosynthesis, respiration, C:N and photophysiology. | Fit and test a model explicitly parameterised for CCMP1629; analyse light/nutrient/temperature response. | Not PCC 7942. Do not transfer fitted parameters to PCC 7942 without independent evidence. Steady-state design is not a full transient trajectory. |
| BCO-DMO 807026 | S. elongatus CCMP1629 | Series 4A phosphate, nitrate and nitrate+nitrite measurements. | Nutrient response and N/P boundary checks paired with matching experiment metadata. | Verify sample identifiers, units and cross-dataset alignment before joining. |
| BCO-DMO 806998 | S. elongatus CCMP1629 | Series 4A pH observations. | pH response and carbonate-system context when paired with alkalinity and dissolved inorganic carbon evidence. | pH alone is insufficient to calculate carbonate speciation; do not enable CO2 gas-transfer mapping from pH alone. |
| BCO-DMO 808174 | S. elongatus CCMP1629 | Raw fluorescence readings for photophysiology calculations, Series 4A. | Recompute fluorescence-derived endpoints using the documented protocol; preserve raw readings and processing script. | Raw fluorescence is not a direct growth or oxygen-transfer measurement. |
| UC Davis / Aalto-hosted lettuce NFT dataset (2025) | Butterhead lettuce, Lactuca sativa var. capitata | 70-plant, two-tier NFT system; 30-minute environment/nutrient-solution records and daily fresh-biomass measurements for 18 reference plants. | Crop growth, thermal/humidity response, reservoir/EC covariates and image-to-biomass evaluation. | The description lists water/air temperature, RH, EC and reservoir volume; it does not by itself provide complete ion-specific N/P uptake fluxes. Confirm canonical DOI/version before ingestion. Dataset portal reports CC BY 4.0. |
| USDA Ag Data Commons / Figshare: Hydroponic Cultivation of Bibb Lettuce in NPK-Limited Conditions | Bibb lettuce | Time-series measurements across the full crop lifecycle, with replicated and pseudo-replicated experimental structure and N/P/K limitation treatments. | Nutrient-response and growth calibration for the stated lettuce system; assess NPK limitation. | Preserve replicate hierarchy; do not treat pseudo-replicates as independent biological replicates. Dataset reports CC0 1.0. |

## Source links

- BCO-DMO 811093: https://www.bco-dmo.org/dataset/811093/description
- BCO-DMO 807026: https://www.bco-dmo.org/dataset/807026
- BCO-DMO 806998: https://www.bco-dmo.org/dataset/806998
- BCO-DMO 808174: https://www.bco-dmo.org/dataset/808174
- UC Davis / Aalto-hosted lettuce dataset: https://research.aalto.fi/en/datasets/lettuce-dataset-with-rgb-canopy-images-biomass-nutrient-solution-/
- USDA Ag Data Commons dataset: https://agdatacommons.nal.usda.gov/articles/dataset/Hydroponic_Cultivation_of_Bibb_Lettuce_in_Nitrogen_Phosphorus_Potassium_NPK_-Limited_Conditions/28801286

## Admission gate before fitting

For every dataset:
1. Retrieve the original archive and landing-page metadata; record retrieval date, version, DOI/identifier, licence and checksum.
2. Preserve original files unchanged. Store processed data as a separately hashed derivative with a reproducible transformation script.
3. Record experimental unit, biological replicate, technical replicate, treatment, cultivar/strain, vessel/system, sampling frequency, units, detection limits and missingness.
4. Reconcile timestamps, day-after-transplanting conventions, dry/fresh mass, culture volume, illuminated area, irradiance units and concentration/mass bases.
5. Check whether model states and observed variables are commensurate. Do not infer oxygen production from biomass alone or nutrient uptake from EC alone.
6. Record exclusions and preprocessing decisions before calibration.

## Calibration and validation split

- Split by independent experiment, reactor, batch, growth cycle or site—not random individual rows from a single trajectory.
- Use calibration data to estimate parameters; retain a separate experiment or batch for validation.
- If only one experiment exists, a within-experiment temporal holdout is a development diagnostic, not independent external validation.
- Freeze model version and analysis plan before final validation.
- Keep algal and crop parameter sets separate. A shared resource ledger does not imply shared physiological parameters.

## First model-specific scopes

1. CCMP1629 cyanobacteria: fit only parameters supported by BCO-DMO variables (for example steady-state growth/photophysiology response). Preserve strain identity. Do not label this PCC 7942 calibration.
2. Lettuce NFT: fit crop growth response only for measured biomass and measured environmental variables. Use the NPK-limited Bibb lettuce dataset to assess nutrient limitation only after ion-specific variables and replicate structure are inspected.
3. PCC 7942: no species-specific parameter fit is admitted until a PCC 7942 dataset with relevant measured endpoints is located or generated.

## Required calibration report

Include parameter bounds and rationale, objective function, optimizer/version, initial and fitted values, convergence status, local sensitivity/Jacobian rank, residual plots by regime, training/holdout definition, uncertainty limitations and a signed reviewer decision.

The GAIAGENESIS parameter-fit utility is a numerical aid only. It cannot determine whether model equations are biologically adequate, parameters are practically identifiable, or an independent dataset is truly independent.
