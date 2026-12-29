# Dataset Discovery Expansion — Second Research Pass
**Prepared:** 2026-12-29  
**Branch:** `feature/chapter-15-monorepo-foundation`  
**Status:** source discovery and metadata screening only; no dataset in this report is marked retrieved, calibrated or validated.

## Executive result

Nine additional source records have been added to `data/research_dataset_admission_queue.json`. The highest-value new additions are:

1. **NREL/DOE DISCOVR (2018–2021):** multi-year outdoor algae cultivation composition, pond-water chemistry, YSI instrumentation and weather. The catalogue lists 13 resources, including four annual cultivation-composition CSVs, four YSI CSVs and four weather CSVs plus landing page. It reports AFDW, optical density, productivity, lipid/carbohydrate/protein/ash composition, nutrients and operational events. This is the strongest newly found algae process dataset for field-scale productivity and climate-response analysis.
2. **ATP3 Unified Field Study Data:** curated multi-site, multi-season outdoor algae harvest, biomass-composition, climate and instrumentation data. Public access is linked through OSTI (DOI 10.7799/1400389); an alternate catalogue lists harvest and daily instrumentation CSVs plus data definitions. Strong for site/season holdout and climate robustness, not flat-panel calibration.
3. **Zenodo nutrient dosing experiment (10.5281/zenodo.17794636):** one 52.9 kB workbook, 28-day Red Batavia lettuce experiment, three nutrient-management regimes, macro/micronutrient chemistry, EC, destructive fresh/dry harvest and morphology. This is a compact high-value candidate for nutrient-ratio drift and crop response; a true nutrient mass balance requires volume and dosing/removal metadata.
4. **NASA Veggie/OSDR lettuce studies (OSD-267/268/269):** flight and ground crop material, sample metadata, microbial and nutritional/elemental analyses. Useful for crop quality and food-safety evidence; not a continuous crop-growth or nutrient-uptake series.
5. **MassIVE MSV000096184 / PXD057121:** complete-public PCC 7942 cscB/SPS light/dark TMT proteomics and redox regulation. Valuable mechanistic companion to PB-DP5/PB-DP3, but engineered strain context and protein abundance are not flux.

## Candidate register and scientific use

| Candidate | Public record / DOI | Measurements and scale | Proposed capability | Main limitation |
|---|---|---|---|---|
| NREL DISCOVR 2018–21 | [Data.gov catalogue](https://catalog.data.gov/dataset/development-of-integrated-screening-cultivar-optimization-and-verification-research-discov) | Annual algae cultivation composition, AFDW, OD, productivity, biochemical composition, nutrients, pond events, YSI chemistry, weather; 13 catalogue resources | Event-aware outdoor algae productivity/composition benchmark; seasonal/site holdouts | Outdoor ponds, multi-strain and multi-site; no direct transfer to flat-panel or underwater geometry |
| ATP3 UFS | [OSTI package](https://www.osti.gov/servlets/purl/1400389/) · [catalogue](https://data.amerigeoss.org/dataset/atp3-unified-field-study-data) · DOI 10.7799/1400389 | Multi-site and four-season algae cultivation; curated climate, harvest and biomass composition; harvest/instrumentation CSVs listed | Independent site/season robustness and weather-response analysis | Must reconstruct strain/site/event hierarchy and definitions |
| Nutrient dosing | [Zenodo](https://zenodo.org/records/17794636) · DOI 10.5281/zenodo.17794636 | 28-day Red Batavia; three regimes; nutrient solution chemistry; macro/micronutrients; EC; fresh/dry harvest and morphology; one 52.9 kB XLSX | Nutrient ratio drift, crop yield and nutrient-management comparison | One experiment; concentration change alone is not uptake without volume/addition/removal |
| IoT4Lettuce | [Zenodo](https://zenodo.org/records/20759414) · DOI 10.5281/zenodo.20759414 | 45 plants, two cultivars, 3 N concentrations, 2 irrigation rates, 42 days; 3D point clouds, RGB/multispectral, SPAD, fluorescence, morphology and nutrition | Plant-level sensor-to-trait prediction and fertigation response | 39.1 GB ZIP; selective retrieval required; only 45 plants |
| HydroGrowNet v5 | [Mendeley](https://data.mendeley.com/datasets/g6cm3v3wdp/5) · DOI 10.17632/g6cm3v3wdp.5 | Three consecutive 30-day NFT runs; >390,000 images and synchronized water temperature, EC, pH metadata | Visual monitoring/anomaly detection fused with sensor time series | Need establish biomass reference labels, exact file inventory and run independence; large image corpus |
| LAB-Lettuce | [Mendeley](https://data.mendeley.com/datasets/b82wmb5yj6/1) · DOI 10.17632/b82wmb5yj6.1 | 8,519 full images, 30,881 crops, 24 cameras, 87 camera-position trajectories, 15-day period, irrigation interruption | Cross-camera growth trajectory and irrigation-interruption detection | Biomass/nutrient ground truth not established; large image archives |
| NASA Veggie lettuce | [OSD-267](https://osdr.nasa.gov/bio/repo/data/studies/OSD-267), [OSD-268](https://osdr.nasa.gov/bio/repo/data/studies/OSD-268), [OSD-269](https://osdr.nasa.gov/bio/repo/data/studies/OSD-269) · DOI 10.26030/0cpc-g985, 10.26030/hjw6-kp78, 10.26030/v5qm-x626 | Outredgeous lettuce flight/ground samples, planting metadata, microbiome 16S/ITS, elemental and nutritional quality; OSD-267 page reports 12 samples | Crop quality, elemental composition and food-safety evidence | Not continuous growth/uptake data; file-level licensing and sample maps must be audited |
| NASA multi-species Veggie microbiome | [OSD-412](https://osdr.nasa.gov/bio/repo/data/studies/OSD-412) · DOI 10.26030/0jpd-te04 | Lettuce, mizuna and Waldmann's Green; root/leaf/pillow microbial communities in ISS Veggie | Microbial ecology and food-safety screening | Taxonomy alone does not demonstrate functional nutrient cycling |
| PCC 7942 redox proteome | [MassIVE MSV000096184](https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096184) · PXD057121 · DOI 10.25345/C5HX1630P | Complete-public TMT16/global proteomics under light/dark perturbation; PCC 7942 cscB/SPS | Mechanistic pathway response for redox/carbon metabolism | Engineered cscB/SPS strain; no flux inference from protein abundance |

## Priority order

### P0 — obtain and inspect small, high-information data first
- **DATA-031 DISCOVR:** fetch the 12 CSVs, inspect headers/units/row counts, preserve year and site/pond identifiers, produce a field coverage report. This should be first because it materially expands the algae evidence base beyond the six BCO-DMO tube datasets.
- **DATA-032 ATP3:** retrieve harvest and instrumentation tables plus definitions; compare its experimental hierarchy and variables with DISCOVR. Determine overlap before combining.
- **DATA-033 nutrient dosing workbook:** fetch the 52.9 kB workbook, preserve original bytes, audit sheets/formulas and replicate structure; derive concentration trajectories and only close mass balances where dosing/volume data exist.
- **DATA-039 MassIVE redox proteome:** audit actual file inventory, metadata and sample design; if accessible, retrieve processed quantification tables before large raw spectra.

### P1 — high scientific value, controlled retrieval
- **DATA-037 NASA OSDR lettuce studies:** fetch metadata/sample tables and processed outcomes first; do not pull every raw sequencing file unless microbiome analysis is selected.
- **DATA-034 IoT4Lettuce:** 39.1 GB archive is too large for a blind full download. Inspect archive member inventory and prioritize small tabular metadata, FAIR tables and a stratified sample of sensor/reference files. Only expand if plant-level labels join.
- **DATA-035 HydroGrowNet:** inspect file list and data composition docs first; then download sensor tables and a small image sample. No biomass prediction until reference labels are demonstrated.

### P2 — specialist image or microbiome capability
- **DATA-036 LAB-Lettuce:** use only if an explicit vision/irrigation interruption benchmark is planned.
- **DATA-038 OSD-412:** use for food-safety/microbial ecology, not mass balance.

## Scientific admission rules

1. A repository record, API adapter, submodule, download or successful CI run is not scientific capability.
2. Separate discovery, provider file inventory, retrieval, checksum verification, schema/QC, analysis, calibration and validation.
3. Preserve raw bytes, provider version, license, retrieval timestamp, URL, checksums, sample hierarchy, units, time basis and data dictionary.
4. Split at the independent experimental unit (reactor, pond, site, crop run, plant, batch or campaign), never random rows or image crops.
5. Never infer nutrient uptake from concentration alone: require reservoir volume, dosing, additions, removals, dilution, harvest and sampling losses.
6. Never infer O2/CO2 flux from biomass, pH, RNA or protein abundance alone.
7. Keep organism/strain boundaries explicit: BCO-DMO CCMP1629 is not PCC 7942; MassIVE MSV000096184 is PCC 7942 cscB/SPS, not wild-type PCC 7942; DISCOVR/ATP3 parameters remain strain- and process-specific.
8. For large archives, inventory first, select a scientifically justified subset, set explicit byte/file limits and document what is intentionally excluded.
9. Every analysis must report missingness, replicate count, units, uncertainty, identifiability, residuals and independent holdout metrics where prediction is attempted.
10. Candidate status remains `DISCOVERY` until actual source files and terms have been verified. No candidate in this report is calibrated or validated.

## What this adds to the GAIAGENESIS evidence architecture

- **Algae productivity and environmental response:** DISCOVR + ATP3 complement BCO-DMO lab-scale composition/photophysiology, while remaining field-process analogues.
- **Crop nutrient dynamics:** the Red Batavia dosing experiment complements the Bibb NPK treatment datasets and the existing Zenodo butterhead lettuce image/biomass dataset.
- **Crop sensing and control:** IoT4Lettuce and HydroGrowNet can benchmark sensor fusion, image-derived state estimation and interruption detection, but only where reference labels and experimental splits are valid.
- **Biological quality and microbiome:** NASA Veggie records add food-safety and crop quality dimensions, not growth kinetics.
- **PCC 7942 mechanism:** PB-DP3/PB-DP5 plus MassIVE redox proteomics can support a mechanistic carbon-partitioning evidence layer; none of these alone establishes gas exchange or closed-loop mass balance.

## Sources checked
- Data.gov/NREL DISCOVR catalogue and file descriptions: https://catalog.data.gov/dataset/development-of-integrated-screening-cultivar-optimization-and-verification-research-discov
- ATP3 NREL dataset DOI 10.7799/1400389: https://www.osti.gov/servlets/purl/1400389/
- Zenodo nutrient solution dataset DOI 10.5281/zenodo.17794636: https://zenodo.org/records/17794636
- Zenodo IoT4Lettuce DOI 10.5281/zenodo.20759414: https://zenodo.org/records/20759414
- HydroGrowNet v5 DOI 10.17632/g6cm3v3wdp.5: https://data.mendeley.com/datasets/g6cm3v3wdp/5
- LAB-Lettuce DOI 10.17632/b82wmb5yj6.1: https://data.mendeley.com/datasets/b82wmb5yj6/1
- NASA OSDR OSD-267/268/269 and OSD-412: links in candidate register.
- MassIVE MSV000096184 / ProteomeXchange PXD057121: https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096184
