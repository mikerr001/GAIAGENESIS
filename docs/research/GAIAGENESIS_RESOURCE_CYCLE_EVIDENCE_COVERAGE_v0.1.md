# GAIAGENESIS Resource-Cycle Evidence Coverage Matrix v0.1

**Prepared:** 2026-12-29  
**Branch:** `feature/chapter-15-monorepo-foundation`  
**Purpose:** map available research evidence to the coupled algae–crop resource-cycle claims the digital twin must eventually support. This is an evidence inventory, not a validation report.

## 1. Evidence-level vocabulary

- **DIRECT:** the named quantity was measured by a method described in the source.
- **AGGREGATED:** the source provides summary or averaged values, not the original measurement stream.
- **PROXY:** a correlated state/marker is available, but it is not the requested flux or inventory.
- **ANALOGUE:** measurements exist, but organism, geometry, scale, operating regime or environment differs from the target.
- **ABSENT:** no source in the current admitted/discovered set supplies the needed measurement.
- **UNRESOLVED:** the provider metadata suggests the quantity exists, but raw-file inventory or definitions have not been audited.

Evidence status is source-specific. A direct measurement in a different species or reactor is not direct calibration evidence for the target.

## 2. Coverage matrix

| GAIAGENESIS capability | Best current evidence | Evidence level | What can be tested now | What remains unsupported |
|---|---|---|---|---|
| Algae biomass/productivity | BCO-DMO Series 4A CCMP1629; ATP3 UFS-2 KA32 raw/profiled; UFS-1/3/4/5/6 pending (KA32 and LRB-AZ-1201 in strain-specific campaigns); DISCOVR outdoor algae; MDPI 2022 raceway paper; Vaz et al. 2026 yearlong pilot (published benchmark only; raw data confidential) | DIRECT/AGGREGATED, all ANALOGUE to target architecture or species | Reproduce source-specific growth/productivity summaries; test event/harvest handling and climate covariates | No single source gives validated target-strain parameters for the proposed underwater flat-panel system |
| PCC 7942 carbon partitioning | PNNL PB-DP5 sucrose time series; GEO GSE288532 transcriptomics; MassIVE MSV000096184 engineered cscB/SPS proteome | DIRECT for measured sucrose/protein/RNA quantities, PROXY for metabolic mechanism | Circadian timing, secretion time-course and pathway hypothesis reproduction | No complete PCC 7942 biomass + CO2 fixation + O2 evolution + nutrient uptake balance |
| Algae N/P supply and utilization | ATP3 UFS-2 raw and profiled (326/326 harvest joins; N/P provider metrics not independently reconstructed); UFS-1/3/4/5/6 pending; MDPI wastewater inlet/outlet average N/P; DISCOVR pond chemistry; Vaz et al. 2026 published N/P mass-balance benchmark (raw data confidential) | AGGREGATED/UNRESOLVED/ANALOGUE | Audit provider-derived metrics, compare concentration-removal indicators, model data-quality gates | Independent biological uptake requires dosing, reservoir/pond volume, inflow/outflow, dilution, sampling and harvest terms; target-strain uptake remains absent |
| Algal oxygen evolution | MDPI 2022 Clark-electrode light-response ranges; ATP3 DO instrumentation | DIRECT ex-situ oxygen evolution in mixed community; DO is PROXY state | Reproduce published Pmax/respiration ranges and keep ex-situ flux distinct from in-situ DO saturation | No validated oxygen evolution kinetics for target strain and target geometry; no closed reactor gas-transfer calibration |
| Algal CO2 fixation / transfer | ATP3 pH, DO and PAR; MDPI wastewater pond observations; BCO-DMO DIC/pH | PROXY/ANALOGUE | Carbonate and sensor-state handling; exploratory cross-variable checks | pH/DIC/DO alone do not identify gas transfer or net fixation; direct CO2 uptake plus gas flow/volume and carbon inventory are missing |
| Crop biomass trajectory | Zenodo butterhead lettuce one-cycle dataset; EDEN ISS 2018 crop biomass OSD-895; NASA KSC BPC Tables 6–7; NASA historical wheat/soybean; nutrient-dosing Red Batavia workbook | DIRECT/AGGREGATED, crop-specific | Plant/crop cohort trajectories, harvest scheduling and dry/fresh mass distinctions | No universal crop-growth law; species/cultivar and hardware effects remain distinct |
| Crop nutrient uptake | NASA KSC BPC Table 9 average cation/acid replenishment; NASA soybean daily nutrient-use report (PDF listed, extraction pending); wheat metadata-only record with no downloadable report; head-lettuce flow study tissue accumulation; Red Batavia solution chemistry; USDA Bibb NPK workbooks | DIRECT/AGGREGATED/ANALOGUE | Crop-side nutrient response and accounting method reconstruction | Lettuce ion-specific uptake cannot be inferred from EC or concentration alone without full solution volume and addition/removal records |
| Crop-residue mineralization and nutrient recovery | NASA I-SAB 8 L aerobic CSTR; NASA-TM-113078 crop-specific leaching/ash recovery (n=3 mean/SD); NASA-TM-107557 leaching summary; 3-stage anaerobic/yeast/nitrification train | DIRECT/AGGREGATED for process settings, CO2-C and effluent mineral concentrations; element-specific crop-residue recovery with n=3 SD; raw logger data absent | Reproduce Table 1 process-response summaries, compare effluent/leachate concentrations, test HRT and solids-loading bookkeeping | No complete residue elemental inventory → reactor effluent mass balance; nitrogen recovery absent in TM-113078; leachate organic carbon can be phytotoxic; dry-weight loss confounds residual solids, microbial biomass and mineral release; source reuse restrictions apply |
| Crop water use / transpiration | NASA KSC BPC Table 9 crop-average water use and Table 6 condensate totals; NASA wheat transpiration metadata; NASA soybean reservoir water/condensate report; EDEN ISS NDS tank level/volume telemetry | DIRECT/AGGREGATED/ANALOGUE | Reproduce daily crop water-accounting methods and telemetry QA | No single source gives a synchronized lettuce transpiration + reservoir + condensate + crop biomass balance |
| Atmosphere/lighting/nutrient-delivery controls | EDEN ISS 2020, 97 channels at 5-minute cadence; Vaz et al. 2026 15-minute pH/DO/temperature and weather/PAR (published benchmark only) | DIRECT sensor streams, retrieval pending | Clock alignment, sensor QC, missingness, anomaly detection and subsystem state reconstruction | Sensor telemetry alone does not identify plant uptake, crop flux or closed material balance |
| Kenya ASAL forcing | CHIRPS, NASA POWER, KMD/KAOP and soil products in candidate register | ENVIRONMENTAL FORCING only | Spatial/temporal forcing comparison, thermal and water-demand scenario envelopes | Not biological calibration; site-specific station/grid selection and high-frequency data remain to be assembled |
| Underwater pressure, buoyancy, corrosion and structural lifetime | Engineering models and design inputs, not the biology datasets above | ABSENT as empirical validation | Analytical/simulation screening and sensitivity analysis | Field validation data for long-term underwater materials, biofouling, pressure cycling, mooring and failure modes |

## 3. What is actually measurable with the current evidence

### 3.1 Algal process analogue

The strongest near-term quantitative exercise is the ATP3 UFS campaign family, beginning with UFS-2:
- reconcile harvest event volume, AFDW concentration and harvested mass;
- quantify missingness, crash events, site/pond effects and harvest intervals;
- compare provider-reported N/P metrics with primary inputs where available;
- test out-of-site/pond descriptive prediction.

UFS-2 cannot independently close N/P balances until raw dosing and volume terms are confirmed. UFS-3/4/5 add separate KA32 and LRB-AZ-1201 harvest/dilution comparisons; UFS-6 contains two distinct experiments and must be split by phase. Use campaign-level holdouts. Its PAR sensor was connected to only one pond, and its composition table averages technical replicates.

### 3.2 Oxygen process analogue

The MDPI Biology 2022 study provides ex-situ Clark-electrode oxygen evolution/respiration ranges and separate in-situ DO saturation observations. The article-derived transcription is committed under `data/research/article_derived/MDPI_Biology_2022_1380/`.

This supports a measurement-method consistency check. It does not supply a target-strain oxygen model or a continuous DO-to-flux conversion.

### 3.3 Crop and control analogues

NASA wheat/soybean records are unusually useful for daily crop carbon/water/nutrient accounting. EDEN ISS is unusually useful for high-frequency multi-subsystem sensor and control-state reconstruction. These evidence layers can be coupled only after their clock, units, spatial scope and measurement methods are reconciled; they are not one synchronized experiment. Vaz et al. is not raw data and its HRT comparison is confounded by reactor assignment.

## 4. Critical missing evidence for a defensible digital biosphere

The project still lacks a single experiment that measures, on the same coupled system and compatible time base:

1. algal biomass and crop biomass (dry mass and composition);
2. algal and crop N/P inventories, dosing, reservoir volumes, dilution and harvest removal;
3. direct algal O2 evolution and CO2 uptake or a validated gas-phase balance;
4. crop canopy CO2 exchange and transpiration;
5. water inventory, additions, condensate, evaporation and sampling losses;
6. subsystem states, sensor calibration, actuator events and controller timing;
7. biological replicates and independent holdout campaigns.

This is the key scientific gap. Adding more software repositories cannot close it.

## 5. Recommended evidence acquisition sequence

1. **ATP3 UFS-2 first.** Start with the 1.46 MB operation/harvest summary, 50.94 kB harvest file and definition PDFs; then retrieve instrumentation and weather. Do not ingest all 17.15 MB blindly if a smaller slice can test the joins.
2. **ATP3 UFS-3/5, then UFS-4/6.** Retrieve strain-specific harvest/operation files and definitions; preserve UFS-6's two experimental phases separately. UFS-1 is protocol comparability only because it has no harvests.
3. **EDEN ISS telemetry.** 36.3 MB; verify provider MD5, compute SHA-256, inventory ZIP safely, then profile all 97 channels.
4. **Crop-residue recovery.** Use the transcribed NASA-TM-113078 and I-SAB tables for source-specific process checks; retrieve raw UFS/EDEN ISS/NASA files only when provider and storage gates are met.
5. **NASA crop flux reports and crop solution chemistry.** Soybean PDF is listed; wheat report has no NTRS download. Retrieve Red Batavia, USDA Bibb and head-lettuce flow source files; calculate uptake only where solution inventory closes.
6. **Target-strain experiment design.** Define a synchronized experiment with biomass, dosing, reservoir volume, gas exchange, PAR, pH/DIC, DO, temperature and timed sampling.

## 6. Promotion rules

- **IMPLEMENTED:** software/module exists.
- **TESTED:** software contract and tests pass on identified environment.
- **CALIBRATED:** parameters fitted against appropriate measurements with identifiability, uncertainty and grouped holdout results.
- **VALIDATED:** frozen model independently tested against a genuinely independent experiment/campaign.

A module may be TESTED while its biological parameters remain uncalibrated. A dataset may be retrieved and QC-passed while still being only an analogue. No source in this matrix alone validates the integrated GAIAGENESIS underwater or Kenya ASAL biosphere.

## 7. Immediate engineering consequence

The current architecture should keep distinct evidence adapters and separate state/flux channels for:
- biomass concentration and harvested mass;
- dissolved nutrient concentration and nutrient inventory/uptake;
- dissolved oxygen state and oxygen evolution/gas-transfer flux;
- pH/DIC state and CO2 fixation/gas transfer;
- tank level/volume and crop water uptake/transpiration;
- transcript/protein abundance and metabolic flux.

This separation is a non-negotiable coupling-layer rule.
