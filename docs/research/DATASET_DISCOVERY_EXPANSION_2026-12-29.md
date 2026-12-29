# GAIAGENESIS Dataset Discovery Expansion
**Research date:** 2026-12-29  
**Target branch:** `feature/chapter-15-monorepo-foundation`  
**Status:** discovery and triage; newly identified sources are not yet ingested or admitted as calibration evidence  
**Companion documents:** [Experimental Dataset Admission Plan](EXPERIMENTAL_DATASET_ADMISSION_v0.1.md), [Dataset Ingestion and Admission](DATASET_INGESTION_AND_ADMISSION_v0.1.md), `data/research_dataset_candidates.json`

## 1. Purpose and decision

This document expands the existing approved dataset programme. It distinguishes (a) direct species/crop evidence, (b) process analogues, (c) environmental forcing/boundary data, and (d) independent validation candidates. These categories must not be conflated.

**Recommended sequence:**
1. Finish ingestion and quality review of the six already-approved BCO-DMO Series 4A files and their first CCMP1629 analysis.
2. Ingest the two already-approved lettuce datasets and verify the separate Bibb validation dataset's provenance and independence.
3. Add the newly discovered PCC 7942 and bubble-column PBR datasets as separately scoped research records.
4. Build a Kenya ASAL environmental forcing bundle from KAOP/KMD, CHIRPS, NASA POWER and iSDAsoil; preserve each source's native spatial/temporal resolution and uncertainty.
5. Do not claim a validated algae–crop closed loop until compatible algae and crop observations overlap in time, compartments, units and experimental conditions.

## 2. Highest-value newly discovered biological datasets

### D1 — PCC 7942 extracellular metabolomics / sucrose time series
- **Source:** MassIVE dataset MSV000096722, DOI `10.25345/C59K4652C`
- **Organism:** `Synechococcus elongatus` PCC 7942.
- **Reported content:** GC-MS extracellular metabolite profiling focused on sucrose and carbon partitioning; samples are described across a light/dark-to-constant-light transition with multiple sub-day sampling points.
- **Potential GAIAGENESIS use:** strain-matched circadian/carbon-partitioning evidence; a possible bridge to the existing PCC 7942 KaiABC scaffold, provided the actual downloadable files contain quantitative, interpretable observations and sufficient metadata.
- **Limitations:** metabolomics/sucrose observations are not a complete biomass, oxygen-production, CO2-uptake or nutrient-uptake time series. Do not infer those fluxes from sucrose alone. The landing record is marked partial public; verify access, file inventory, licence and metadata before coding an importer.
- **Priority:** P1 discovery / metadata verification; P2 ingestion after access and licence check.
- **URL:** https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096722

### D2 — PCC 7942 chemical-modulator biomass/productivity dataset
- **Source:** Mendeley Data, DOI `10.17632/h5cp7s67h2.2`, version 2 (2025-03-24).
- **Organism:** `Synechococcus elongatus` PCC 7942.
- **Reported content:** preliminary biomass/productivity measurements under chemical-modulator treatments.
- **Potential use:** strain-specific exploratory response comparisons and identifying treatment covariates for future controlled experiments.
- **Limitations:** preliminary chemical-modulator design is not a general light/temperature/nutrient kinetic dataset; treatment effects and concentrations must be inspected. Do not use as baseline growth kinetics or infer environmental response outside its design.
- **Licence:** CC BY 4.0 as reported by the repository; retain attribution and verify the exact version metadata.
- **Priority:** P2, after raw file and replicate audit.
- **URL:** https://data.mendeley.com/datasets/h5cp7s67h2/2

### D3 — Bubble-column photobioreactor sensor + biomass dataset (process analogue)
- **Source:** Mendeley Data, DOI `10.17632/c7f34t83pd.3`, version 3 (2025-07-07); associated Data in Brief article DOI `10.1016/j.dib.2025.112003`.
- **Organism:** `Verrucodesmus verrucosus` (not either GAIAGENESIS cyanobacterial strain).
- **Reported content:** 1,080 observations with biomass and monitored irradiance, temperature, pH, nitrate, dissolved oxygen, gaseous O2, gaseous CO2 and electrical conductivity from a bubble-column reactor.
- **Potential use:** adapter and sensor-data pipeline testing; time-series schema design; process-model benchmarking; exploring relationships among measured reactor variables; informing a future PBR instrumentation plan.
- **Limitations:** different organism, medium, reactor, light regime and experimental conditions. It is **not** calibration or validation data for PCC 7942, CCMP1629, or the GAIAGENESIS flat-panel geometry. The published dataset description mentions interpolation/outlier preprocessing; obtain and preserve raw observations and preprocessing details separately. Do not transfer fitted parameters across taxa.
- **Licence:** CC BY 4.0 as reported by Mendeley Data.
- **Priority:** P1 for process-data importer/contract tests; P2 for exploratory analogue analysis only.
- **URLs:** https://data.mendeley.com/datasets/c7f34t83pd/3 ; https://doi.org/10.1016/j.dib.2025.112003

### Existing BCO-DMO Series 4A programme — preserve strain boundary
The six ingested CC BY 4.0 datasets (807402, 807026, 807010, 806998, 808174, 807327) concern `S. elongatus` CCMP1629. They are useful for carbon/nitrogen/chlorophyll, nutrients, DIC, pH, fluorescence and cell abundance/size response. The first reported fit is exploratory and strain-specific. They must not calibrate PCC 7942. Dataset 811093 remains on hold in the project registry until its source revision, primary files and validation status are resolved, even though older/indexed metadata may describe its experimental design.

## 3. Crop and hydroponic evidence

### C1 — UC Davis / Aalto-hosted lettuce NFT dataset (already approved)
- DOI `10.5281/zenodo.16912088`; CC BY 4.0 as recorded in the project candidate register.
- Butterhead lettuce NFT cultivation with repeated environmental/nutrient-solution observations, canopy imagery and daily fresh biomass for identified plants.
- Use for crop growth trajectories, image-to-biomass research and measured environmental covariates.
- Do not treat electrical conductivity as ion-specific N/P/K uptake. Retain plant identifiers and repeated-measures structure. One cultivation cycle is not independent validation across cultivars or environments.
- URL: https://research.aalto.fi/en/datasets/lettuce-dataset-with-rgb-canopy-images-biomass-nutrient-solution-/

### C2 — USDA Ag Data Commons Bibb lettuce NPK-limitation dataset (already approved)
- DOI `10.15482/USDA/ADC/28801286.v1`; CC0 1.0 as recorded by the dataset catalogue.
- Full-lifecycle hydroponic lettuce observations under N/P/K limitation, with true and pseudo-replication.
- Use for nutrient-limitation response only after file-level inspection of experimental units, treatment structure, variables, units and missingness.
- Never treat pseudo-replicates as independent biological replicates.
- URL: https://agdatacommons.nal.usda.gov/articles/dataset/Hydroponic_Cultivation_of_Bibb_Lettuce_in_Nitrogen_Phosphorus_Potassium_NPK_-Limited_Conditions/28801286

### C3 — Separate Bibb lettuce validation candidate (already approved pending verification)
- DOI `10.15482/USDA/ADC/29646779`.
- Candidate independent crop validation source. Confirm source version, licence, file inventory, cultivar, experimental design and independence from C2 before assigning `VALIDATION` role.
- URL: https://doi.org/10.15482/USDA/ADC/29646779

**Crop gap:** these datasets do not automatically supply a complete, simultaneous, ion-specific crop uptake flux vector (C/N/P/O/H2O) suitable for coupling to algae. The project should model only directly measured endpoints and explicitly bounded derived quantities.

## 4. Kenya ASAL environmental forcing and site context

These are boundary-condition sources, not biological calibration datasets.

### K1 — Kenya Agricultural Observatory Platform (KAOP) / AgData Hub
- **Source:** ILRI/CGIAR platform integrating KMD weather information, CHIRPS, TAMSAT, ARC2, forecasts and wider agricultural data streams.
- **Use:** Kenya-specific context, observed/forecast weather access, rainfall comparison and potential county/site selection.
- **Limitations:** identify the exact underlying product, station/grid, period, units, licence and retrieval timestamp for every extracted series. A dashboard display is not itself a versioned dataset.
- **URLs:** https://kenya.agdatahub.ilri.org/ ; https://www.cgiar.org/news-events/news/foundation-transforming-kenyas-agriculture-kaop-agdata-hub/

### K2 — CHIRPS precipitation
- **Source:** Climate Hazards Center CHIRPS, long-term gridded rainfall record (1981 to near-present; product versions and latency vary).
- **Use:** rainfall climatology, drought/seasonality, ASAL boundary-condition scenarios and historical weather stratification.
- **Limitations:** precipitation only; not a substitute for local station observations, solar radiation, humidity or wind. Record product version, grid cell, calendar, missingness and extraction date.
- **URL:** https://www.chc.ucsb.edu/data/chirps

### K3 — NASA POWER daily meteorology and solar data
- **Source:** NASA POWER daily API; CSV/JSON and other formats; global solar and meteorological time series.
- **Use:** solar radiation, temperature, humidity and wind forcing for site-level scenario construction and energy-storage studies.
- **Limitations:** gridded/reanalysis-derived product, not on-site sensor truth. Respect native resolution (meteorology and solar products have different grid resolutions); retain UTC versus Local Solar Time explicitly. Do not downscale to fictitious field-level precision.
- **URL:** https://power.larc.nasa.gov/docs/services/api/temporal/daily/

### K4 — iSDAsoil Africa soil property maps/API
- **Source:** iSDAsoil; 20+ predicted soil properties, nominal 30 m maps, with prediction uncertainty; free API and cloud-optimised GeoTIFF access.
- **Use:** ASAL site context, soil texture/organic carbon/pH and other soil boundary parameters for soil-based field-crop scenarios; identify candidate sites and uncertainty.
- **Limitations:** modelled spatial predictions, not direct measurements at the proposed enclosure. API excludes water bodies and deserts according to developer documentation; do not assume coverage for a desert coordinate. Check property layer, depth, units, uncertainty, API terms and location coverage before use. It is not needed for a fully hydroponic enclosure except for site/environment context.
- **Licence:** CC BY 4.0.
- **URLs:** https://www.isda-africa.com/isdasoil/ ; https://www.isda-africa.com/isdasoil/developer/ ; https://registry.opendata.aws/isdasoil/

### K5 — Global Yield Gap Atlas (Kenya)
- **Source:** Kenya country page provides yield-gap and propagated-weather downloads and crop-calibration material.
- **Use:** external context for rainfed field-crop scenarios and crop-model boundary assumptions.
- **Limitations:** the page states CC BY-NC-SA 4.0 for general use and requires a commercial licence/fee for private-company use. Because GAIAGENESIS may later become a commercial project, do not ingest or redistribute these files until licence compatibility is reviewed. It is not hydroponic or underwater crop evidence.
- **URL:** https://www.globalyieldgap.org/kenya

## 5. Dataset ranking by intended role

| Rank | Source | Role | Admission status / next action |
|---|---|---|---|
| 1 | Six BCO-DMO Series 4A files | CCMP1629 empirical response | Already ingested; continue QC, parser and experiment-level validation |
| 2 | UC Davis/Aalto lettuce NFT | Lettuce biomass/environment | Approved; implement Zenodo retrieval and inspect raw files |
| 3 | USDA Bibb NPK | Lettuce nutrient response | Approved; implement Figshare retrieval; audit replicate hierarchy |
| 4 | USDA Bibb separate validation | Independent crop validation | Approved pending metadata, licence and independence verification |
| 5 | PCC 7942 MassIVE MSV000096722 | Strain-matched circadian/metabolite evidence | Newly discovered; partial-public access and licence/file review |
| 6 | PCC 7942 Mendeley h5cp7s67h2.2 | Strain-matched treatment response | Newly discovered; inspect raw files, design and replicates |
| 7 | Verrucodesmus PBR sensor dataset | Process analogue / adapter tests | Newly discovered; never cross-calibrate taxa |
| 8 | KAOP + CHIRPS + NASA POWER | ASAL weather forcing | Source-specific ingestion; retain resolution and timestamps |
| 9 | iSDAsoil | ASAL soil context | API/GeoTIFF extraction; preserve model uncertainty and coverage caveats |
| 10 | GYGA Kenya | Field crop context | Licence review before download/use |

## 6. Innovative data strategy: build a multi-tier evidence system

### Tier A — Exact biological evidence
Same species/strain or cultivar, measured endpoint, compatible system and comparable operating conditions. Eligible for calibration only after quality and experimental-design review.

### Tier B — Mechanistic/process analogue
Different organism or reactor, but useful measured process variables (e.g. DO, gaseous O2/CO2, irradiance, temperature). Use to test importers, sensor schemas, process hypotheses and experimental design. Never transfer taxon-specific growth parameters.

### Tier C — Environmental forcing
Weather, solar, rainfall, soil and site data. These define scenario inputs and uncertainty ranges; they do not validate biological response.

### Tier D — Literature-derived parameter priors
Digitised or tabulated values from peer-reviewed sources. Keep source extraction, units, context and uncertainty visible. Treat as priors or sensitivity bounds, not a replacement for raw experimental datasets.

### Tier E — Synthetic fixtures
Only software tests, edge cases, conservation checks and deterministic adapter smokes. Tag `SYNTHETIC_TEST_ONLY`; reject them in calibration and validation pipelines.

## 7. High-value technical innovations

1. **Dataset-to-adapter auto-profiling:** on ingestion, inspect CSV/NetCDF/Excel metadata, candidate time columns, units, replicate IDs, missingness, duplicate rows and sampling intervals; generate a review report but never auto-approve.
2. **Experiment-aware split engine:** split by experiment, reactor, batch, plant, treatment group or site—not random rows. Record the split key and ensure no repeated individual leaks between train and validation.
3. **Taxon/cultivar firewall:** require canonical organism identifiers and strain/cultivar IDs in every calibration request. Reject incompatible model/data pairs unless a signed transferability case exists.
4. **Time alignment as a first-class object:** preserve timezone, UTC/LST, light-dark phase, sampling interval, destructive sampling, residence time and aggregation method. Never silently interpolate missing biological measurements.
5. **Unit and dimensional inference with human approval:** suggest unit mappings from headers/metadata, then require explicit approval and dimensional tests. Ambiguous units remain native-only.
6. **Cross-dataset linkage graph:** join BCO-DMO records only on verified treatment/tube/phase/day identifiers; quantify unmatched records and preserve source row IDs. Do not join on row order.
7. **Data lineage and reproducible derivatives:** immutable raw archive, SHA-256, source DOI/version/licence, retrieval time, parser version, transformation script hash and derivative hash.
8. **Active data-gap report:** compare the canonical model state vector against available observed variables. Output a gap matrix showing which fluxes are measured, derivable, prior-only or entirely missing. Use it to design the cheapest next experiment.
9. **Low-cost experimental design optimisation:** use sensitivity analysis and expected information gain to choose the next measurements (e.g. paired biomass + dissolved/gas O2 + DIC/alkalinity + nutrient concentrations), rather than collecting large volumes of low-value data.
10. **Shadow calibration:** fit a model only on its exact-species dataset, then run process analogues as out-of-domain diagnostics. Report domain shift; do not pool the datasets.
11. **Uncertainty-aware forcing:** sample weather/soil uncertainty ranges in scenario ensembles, but label results as scenario uncertainty rather than biological validation.
12. **Dataset licences as machine-enforced policy:** store licence expression, attribution requirements, redistribution restrictions and commercial-use flags in the registry. Block bundling if rights are unclear.

## 8. Immediate implementation tickets

- **DATA-011 — PCC 7942 MassIVE access audit:** record downloadable files, licence, sample design, metabolite units, time points and missing metadata.
- **DATA-012 — PCC 7942 Mendeley importer:** fetch immutable version 2, inspect treatment/replicate schema and create a strain-specific exploratory report.
- **DATA-013 — PBR process-analogue importer:** ingest Verrucodesmus version 3; compare raw versus processed series; tag taxon mismatch and forbid calibration routing to PCC 7942/CCMP1629.
- **DATA-014 — Lettuce Zenodo adapter:** retrieve exact DOI/version, checksum files and preserve plant-level repeated measures.
- **DATA-015 — USDA Figshare adapter:** ingest NPK and validation records; audit pseudo-replication and independence before split assignment.
- **DATA-016 — Kenya forcing bundle:** create a versioned site profile combining KAOP/KMD, CHIRPS and NASA POWER with source-specific timestamps, resolutions and uncertainty.
- **DATA-017 — iSDAsoil query adapter:** query only supported properties/depths; preserve prediction uncertainty and coverage status.
- **DATA-018 — Evidence coverage matrix:** map every canonical state/flux to measured, derivable, prior-only or unavailable data; use it to select the first vertical slice.
- **DATA-019 — Licence policy gate:** machine-check source licence, attribution, redistribution and commercial-use constraints before committing raw data.

## 9. Non-negotiable admission rules

- A dataset's presence in Git is not evidence that it is suitable.
- A DOI or public download is not a licence grant beyond the stated terms.
- A process analogue is not a species-specific calibration dataset.
- Concentration change is not automatically an uptake flux without volume, sampling, replenishment, dilution and mass-balance accounting.
- pH alone is not carbonate speciation; DIC alone is not a gas-transfer coefficient.
- Biomass increase alone does not establish oxygen production or nutrient uptake.
- Weather grids are not on-site measurements.
- Synthetic data never enter calibration/validation.
- Validation data must be independent at the experiment/batch/site level, not merely a held-out row subset.
- Missing data remain missing; no invented values or hidden interpolation.

## 10. Research sources checked

- BCO-DMO Series 4A CCMP1629 source records: https://www.bco-dmo.org/dataset/807402 ; https://www.bco-dmo.org/dataset/807026 ; https://www.bco-dmo.org/dataset/806998 ; https://www.bco-dmo.org/dataset/808174
- PCC 7942 MassIVE metabolomics record: https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096722
- PCC 7942 Mendeley Data record: https://data.mendeley.com/datasets/h5cp7s67h2/2
- Verrucodesmus bubble-column PBR dataset: https://data.mendeley.com/datasets/c7f34t83pd/3 ; https://doi.org/10.1016/j.dib.2025.112003
- Lettuce NFT dataset: https://research.aalto.fi/en/datasets/lettuce-dataset-with-rgb-canopy-images-biomass-nutrient-solution-/
- USDA Bibb NPK dataset: https://agdatacommons.nal.usda.gov/articles/dataset/Hydroponic_Cultivation_of_Bibb_Lettuce_in_Nitrogen_Phosphorus_Potassium_NPK_-Limited_Conditions/28801286
- Kenya AgData Hub: https://kenya.agdatahub.ilri.org/
- CHIRPS: https://www.chc.ucsb.edu/data/chirps
- NASA POWER Daily API: https://power.larc.nasa.gov/docs/services/api/temporal/daily/
- iSDAsoil API and open data: https://www.isda-africa.com/isdasoil/developer/ ; https://registry.opendata.aws/isdasoil/
- Global Yield Gap Atlas Kenya: https://www.globalyieldgap.org/kenya

**Supervisory conclusion:** expand the dataset portfolio by evidence role, not by raw dataset count. The strongest next gain is a compatible measured algae dataset, a measured lettuce dataset with preserved plant-level time series, and a Kenya environmental forcing bundle—then an explicit gap analysis that identifies exactly which coupled fluxes still require new measurements.


## Supervisory source-verification correction (2026-12-29)

A subsequent file-level source audit refined two entries above. This addendum supersedes any earlier wording that implies the files are already available:

1. **Mendeley PCC 7942 chemical-modulator dataset `10.17632/h5cp7s67h2.2`: metadata-only.** The Mendeley version-comparison page explicitly reports “Files not available for this dataset.” Keep this as a literature lead only. Do not create an importer, ingest, fit or use quantitative values unless the authors supply an archive or the repository publishes files. Source: https://data.mendeley.com/datasets/compare/h5cp7s67h2
2. **PCC 7942 circadian metabolomics:** the PNNL DataHub PB-DP5 record (DOI `10.25584/2510499`) states that processed targeted sucrose quantification files and supporting metadata are openly accessible under CC BY 4.0. Prefer that package for initial processed-data ingestion. Its linked MassIVE accession MSV000096722 is marked Partial Public; the public MassIVE page has a blank file count and the file-browser page does not expose a visible file inventory through this review. Therefore MassIVE raw-file availability remains unverified, not ingested. Sources: https://data.pnnl.gov/group/nodes/dataset/34148 ; https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096722
3. **Additional PCC 7942 companion dataset:** PNNL DataHub PB-DP3 links transcriptomics to GEO GSE288532. This is mechanistic transcriptomic context, not direct metabolic flux evidence. Sources: https://data.pnnl.gov/group/nodes/dataset/34147 ; https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE288532
4. **Bubble-column PBR analogue:** Mendeley version 3 describes 1,080 observations and the reactor protocol, but file inventory and raw-versus-processed lineage must be verified before ingestion. It is an organism-specific process analogue for `Verrucodesmus verrucosus`, not a PCC 7942 or CCMP1629 calibration dataset. Source: https://data.mendeley.com/datasets/c7f34t83pd/3

See `DATASET_ADMISSION_AND_INGESTION_EXECUTION_PLAN_v0.2.md` and `data/research_dataset_admission_queue.json` for the authoritative source-specific admission decisions and task order.
