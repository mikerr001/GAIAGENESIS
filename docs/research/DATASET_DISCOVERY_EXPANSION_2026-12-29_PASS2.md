# Dataset Discovery Expansion — Multi-pass Research Record
**Prepared:** 2026-12-29  
**Branch:** `feature/chapter-15-monorepo-foundation`  
**Status:** 32 candidate records are tracked in the admission queue. The ATP3/EDEN ISS raw archives remain pending retrieval; one open-access article's summary tables have been transcribed separately as article-derived data. No new raw archive in this report is calibrated or validated.

## Executive result

Nine additional source records have been added to `data/research_dataset_admission_queue.json`. The highest-value new additions are:

1. **NREL/DOE ATP3 UFS-2:** *Nannochloropsis oceanica* KA32 across testbeds. Its 19 resources include operation/harvest summaries with biomass, N/P supplied and utilized, efficiencies, dilution/harvest events, weather and instrumentation. It is the strongest newly found resource-cycle analogue, subject to recomputing provider-derived N/P metrics.
2. **NREL/DOE ATP3 UFS-4 and UFS-6:** 25 resources each; UFS-4 compares harvest frequency and dilution regimes, while UFS-6 includes separate Chlorella dilution-rate and Nannochloropsis nitrogen-source experiments. Strong for harvest/dilution/nutrient-management submodels, not flat-panel calibration.
3. **NREL/DOE DISCOVR (2018–2021):** multi-year outdoor algae cultivation composition, pond-water chemistry, YSI instrumentation and weather. The catalogue lists annual cultivation-composition, YSI and weather CSVs; it reports AFDW, optical density, productivity, biochemical composition, nutrients and operational events. Strong for field-scale productivity and climate-response analysis.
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

## Critical algae finding: ATP3 UFS-2 / UFS-4 / UFS-6

A second targeted search found three separately catalogued ATP3 experiments. They are more informative than treating ATP3 as one generic archive:

- **UFS-2 (April–May 2014):** *Nannochloropsis oceanica* KA32 across testbeds. The Data.gov record lists 19 resources including harvest, operation/harvest summary, instrumentation, weather and composition tables plus definitions. The operation/harvest summary description explicitly includes harvest volume and biomass/AFDW, pond depth, pH, salinity, temperature, N/P concentrations and N:P ratio, total N supplied/utilized, total P supplied/utilized, nutrient efficiencies/demands and photosynthetic biomass production per PAR/global light energy. This is unusually close to the resource-cycle accounting needed by GAIAGENESIS. **DATA-040 is now the highest-priority algae dataset.** Independently recompute the derived N/P use values from raw event/volume/dosing data before trusting them; do not treat the provider's calculated columns as ground truth.
- **UFS-4 (September–December 2014):** *N. oceanica* KA32 and *Chlorella vulgaris* LRB-AZ-1201 across testbeds; 25 resources. It explicitly compares three harvests per week with multiple dilution rates against one harvest per week with one dilution rate. This can quantify harvest cadence/dilution trade-offs, with strain- and site-grouped holdouts.
- **UFS-6 (March–June 2015):** same two strains but two distinct experimental parts: Chlorella dilution-rate comparison (0.11 vs 0.214 d⁻¹), then Nannochloropsis nitrogen-source testing. It has 25 resources and separate strain-specific harvest, operational, instrumentation and weather tables. Do not merge the two parts into one factorial dataset.

These remain outdoor pond process analogues. They can strengthen algal productivity, nutrient-use, dilution and harvest submodels, but they cannot validate an underwater flat-panel reactor or transfer organism-specific parameters to PCC 7942.

Sources:
- [UFS-2 Data.gov record](https://catalog.data.gov/dataset/unified-field-study-2-ufs-2)
- [UFS-4 Data.gov record](https://catalog.data.gov/dataset/unified-field-study-4-ufs-4)
- [UFS-6 Data.gov record](https://catalog.data.gov/dataset/unified-field-study-6-ufs-6)
- [ATP3 Unified Field Study paper](https://doi.org/10.1038/sdata.2018.267)
- [ATP3 Unified Field Study data package](https://www.osti.gov/servlets/purl/1400389/)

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

## Highest-value closed-environment / bioregenerative life-support datasets

A further search uncovered a particularly important class of sources: datasets that directly measured plant CO2 exchange, water use, nutrient uptake and system telemetry. These are much closer to GAIAGENESIS's coupled-resource accounting problem than image-only crop datasets.

### EDEN ISS 2020 telemetry — 97 sensors, 5-minute cadence

- [Zenodo record](https://zenodo.org/records/11485183), DOI 10.5281/zenodo.11485183.
- Archive size: 36.3 MB; collection spans 2020-01-01 to 2020-12-30.
- 97 sensors; 5-minute interval; reported 105,119 data points per sensor file.
- Subsystems: atmosphere management, illumination, nutrient delivery and thermal control.
- Signals include CO2, PAR, RH, temperature, VPD, nutrient solution EC/pH/level/volume/pressure/temperature and valve states.
- **Capability:** cross-subsystem control analysis, sensor QA, anomaly detection, thermal and nutrient-delivery state reconstruction.
- **Limit:** telemetry does not by itself provide crop biomass, nutrient uptake or a complete material balance. Calibrate sensor channels, reconcile clocks and identify sensor locations before coupling.

### EDEN ISS 2018 crop biomass — Antarctica

- [NASA OSDR OSD-895](https://osdr.nasa.gov/bio/repo/data/studies/OSD-895), DOI 10.26030/8556-mr78, CC0-1.0.
- 26 crops were grown over the 2018 season in a 12.5 m² greenhouse; the record describes more than 268 kg fresh edible biomass and crop-specific edible/inedible biomass, dry-matter ratios and cycle durations.
- NASA record lists a metadata archive and supplementary paper; a secondary structured explorer reports 19 crop cohorts. Retrieve and verify the underlying table before using any derived dashboard values.
- **Capability:** crop portfolio, harvest scheduling, edible/inedible biomass accounting and multi-crop productivity envelope.
- **Limit:** crop cohorts differ in repetition and cycle count; not a balanced factorial experiment or continuous telemetry series.

### NASA wheat closed-chamber flux database — report currently unavailable from NTRS

- [NASA NTRS 19970020087](https://ntrs.nasa.gov/citations/19970020087); NASA-CR-204466; paper DOI 10.1080/01904169309364659. **Current access finding:** NTRS lists no available downloads for this record; alternate record [20040090219](https://ntrs.nasa.gov/search.jsp?R=20040090219) also lists no downloads. The study metadata is valuable, but table digitization is blocked until a legitimate accessible copy is located.
- 20 m² Yecora Rojo wheat crop grown from planting to maturity in a controlled environment.
- Reported daily macro- and micronutrient uptake, canopy CO2 exchange, transpiration, environmental setpoints and carbon/nutrient partitioning at harvest; dry biomass data for 64 growth trays.
- **Capability:** crop-side carbon/water/nutrient accounting structure and daily flux model; unusually relevant to a regenerative life-support balance.
- **Limit:** historical report tables may require digitization. Chamber-average gas exchange must not be assigned to individual trays. Wheat parameters are not lettuce parameters.

### NASA soybean closed-hydroponic flux database — PDF listed

- [NASA NTRS 19980137405](https://ntrs.nasa.gov/citations/19980137405); NASA/TM-1998-207903. NTRS lists a downloadable PDF; it has not yet been retrieved or checksum-verified.
- 97-day, 20 m² McCall soybean crop in a closed controlled environment with recirculating hydroponics.
- Reports daily nutrient and water uptake, condensate production, CO2 exchange, ethylene, tissue dry-mass yields and elemental/proximate composition. CO2 exchange was estimated using closed-chamber concentration changes; water and nutrient accounting used condensate and reservoir/stock additions.
- **Capability:** integrated crop carbon/water/nutrient accounting and whole-system daily exchange model.
- **Limit:** daily stock additions and acid additions must be interpreted from methods, not automatically equated with plant uptake. Historical sensor drift and measurement timing are documented limitations.

### Why these matter

These four records cover gaps that the recent image and growth datasets do not:
- **CO2 exchange:** measured canopy/chamber exchange in historical wheat and soybean studies; CO2 sensors in EDEN ISS telemetry.
- **Water:** daily transpiration or reservoir water use in crop studies; nutrient tank levels/volume and condensate-related context in EDEN ISS.
- **Nutrients:** daily nutrient uptake in wheat/soybean; dosing/EC/pH/volume telemetry in EDEN ISS.
- **System dynamics:** 5-minute EDEN ISS signals across atmosphere, lighting, nutrient delivery and thermal subsystems.

They are not one homogeneous training dataset. They should instead be used as separate evidence layers with species-specific parameters and distinct evidence classes. The strongest next work is to reconstruct the EDEN ISS telemetry schema and digitize the wheat/soybean daily flux tables with page-level provenance.

Sources:
- [EDEN ISS 2020 Zenodo record](https://zenodo.org/records/11485183)
- [EDEN ISS telemetry description and subsystem schema](https://elib.dlr.de/206832/)
- [NASA OSDR OSD-895](https://osdr.nasa.gov/bio/repo/data/studies/OSD-895)
- [NASA wheat database](https://ntrs.nasa.gov/citations/19970020087)
- [NASA soybean database](https://ntrs.nasa.gov/citations/19980137405)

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


## Third discovery pass — cross-site algae baseline and crop hydraulic/quality datasets

**This pass adds four candidates to the admission queue (queue total: 30).** These remain discovery-only; no files were retrieved or analyzed in this pass.

| Candidate | Source and design | What it can support | What it cannot support |
|---|---|---|---|
| ATP3 UFS-1 | [Data.gov UFS-1](https://catalog.data.gov/dataset/unified-field-study-1-ufs-1); Oct–Dec 2013; *Nannochloropsis oceanica* KA32; six ATP3 testbed sites; 16 catalogue resources including pond operation, instrumentation, weather, composition and definitions | Cross-site operational reproducibility, sensor/data completeness, site effects and process comparability | It was the first operational run-through; do not treat it as a high-powered production-response experiment or transfer open-pond coefficients to underwater PBRs |
| NASA OSD-766 / GLDS-672 | [NASA OSDR](https://osdr.nasa.gov/bio/repo/data/studies/OSD-766); 101-day ISS Red Robin tomato experiment; red-rich vs blue-rich lighting; ground control; microbiome; 571 files; CC0-1.0 | Lighting-treatment metadata, microbiome differences and contextual CO2/RH/temperature analysis | Microbiome taxonomy is not nutrient-cycling function; environmental CO2 records are not equivalent to calibrated canopy CO2 exchange flux |
| NASA OSD-655 / LSDS-63 | [NASA OSDR](https://osdr.nasa.gov/bio/repo/data/studies/OSD-655); VEG-04A/B mizuna flight and ground studies; lighting treatments; single terminal vs repeated cut-and-come-again harvest; 37 samples | Crop quality, elemental composition, phenolics/ORAC and harvest-strategy evidence | VEG-04B chemistry pools harvests; this is not a continuous nutrient uptake or gas-exchange time series |
| Head lettuce NFT flow | [SciELO Figshare DOI 10.6084/m9.figshare.12056202.v1](https://scielo.figshare.com/articles/dataset/Head_lettuce_production_and_nutrition_in_relation_to_nutrient_solution_flow/12056202); 0.5, 1, 2 and 4 L/min/channel; five replicates/treatment, 15 plants/replicate | Hydraulic operating-point comparison against yield and tissue nutrient accumulation | Flow and tissue accumulation alone do not close the reservoir nutrient balance; confirm independent experimental unit before fitting |

### Important interpretation

UFS-1 is not simply another algae growth dataset. Its stated purpose was to establish whether six ATP3 sites could execute a common protocol using identical equipment, media, strain and analytical methods. This makes it valuable for estimating site/operator comparability and for deciding whether later ATP3 datasets can be pooled at all. Treat UFS-1 as a reproducibility/operations baseline first.

The two NASA Veggie records add crop-side environmental and quality evidence, but should not be mislabelled as mass-balance datasets. OSD-766's ISS/ground environmental alignment has a 48-hour delay; that offset must be preserved. OSD-655's repeated harvest design must preserve VEG-04A versus VEG-04B, and pooled chemistry must not be expanded into fictitious date-specific values.

The head-lettuce flow experiment provides a practical hydraulic design point for NFT channels. Its published description reports the highest production at 1 L/min/channel, associated with greater nutrient accumulation and use efficiency; that is a result to reproduce from the source data, not a universal optimum. The experiment should inform a lettuce-channel sensitivity study, not a generic PBR or closed-loop nutrient law.

## Updated candidate count and next work

- Admission queue now contains **30 records**.
- Newly added IDs: `NREL-ATP3-UFS1`, `NASA-OSDR-OSD766-TOMATO-MICROBIOME`, `NASA-OSDR-OSD655-MIZUNA-VEGGIE`, and `FIGSHARE-12056202-HEAD-LETTUCE-FLOW`.
- Next highest-value action is no longer to keep expanding the queue indefinitely: begin provider file inventory and selective acquisition for ATP3 UFS-2/1 and EDEN ISS telemetry, then produce dataset receipts with byte counts, hashes, schemas, units, sample hierarchy, missingness and capability tests.

Sources checked in this pass:
- [UFS-1 Data.gov record](https://catalog.data.gov/dataset/unified-field-study-1-ufs-1)
- [NASA OSD-766](https://osdr.nasa.gov/bio/repo/data/studies/OSD-766)
- [NASA OSD-655](https://osdr.nasa.gov/bio/repo/data/studies/OSD-655)
- [Head lettuce nutrient-solution flow dataset](https://scielo.figshare.com/articles/dataset/Head_lettuce_production_and_nutrition_in_relation_to_nutrient_solution_flow/12056202)


## Fourth discovery pass — VEG-05 transcriptome companion

A targeted follow-up to the OSD-766 microbiome record identified a separate but related NASA study:

- **NASA OSD-767 / GLDS-709**, DOI **10.26030/rrtk-h481**, [NASA OSDR record](https://osdr.nasa.gov/bio/repo/data/studies/OSD-767).
- Tomato cultivar: *Solanum lycopersicum* cv Red Robin.
- Experiment context: VEG-05, ISS and Kennedy Space Center ground controls, red-rich and blue-rich light regimes.
- Tissues include leaves and adventitious roots; RNA-seq used to study spaceflight and light-spectrum responses.
- The public study description reports a 100-day crop period with multiple harvests on days 83, 90 and 100; 638 files are reported by the SpaceBio record.
- NASA Open Data metadata reports a US-government-works licence statement. Verify file-level terms from the canonical NASA record before acquisition.
- **Scientific role:** molecular response and mechanistic hypothesis generation for crop stress/light response. It is not a source of direct photosynthetic flux, nutrient uptake, biomass kinetics or enzyme activity.

Do not merge OSD-767 with OSD-766. OSD-766 is a microbiome study (16S/ITS) and lists CC0-1.0; OSD-767 is RNA-seq and has a different licence statement in the NASA Open Data metadata. They share VEG-05 experimental context, but their sample/file inventories and measurement types remain separate.

The queue now contains **31 candidate records**. OSD-767 has been assigned `DATA-051`; no raw files have been retrieved.

Sources:
- [NASA OSDR OSD-767](https://osdr.nasa.gov/bio/repo/data/studies/OSD-767)
- [NASA Open Data OSD-767 record](https://data.nasa.gov/dataset/stress-and-light-spectral-quality-influence-the-transcriptome-of-a-tomato-crop-on-the-inte)
- [OSD-767 study and sample context](https://www.spacebio.space/osdr/OSD-767/)


## Fifth discovery pass — direct oxygen-evolution and nutrient-removal evidence

A particularly relevant open-access paper was identified:

**Masojídek et al. (2022), “Photosynthesis Monitoring in Microalgae Cultures Grown on Municipal Wastewater as a Nutrient Source in Large-Scale Outdoor Bioreactors,” *Biology* 11(10), 1380.** DOI [10.3390/biology11101380](https://doi.org/10.3390/biology11101380); [full article](https://www.mdpi.com/2079-7737/11/10/1380); CC BY 4.0.

The study used two outdoor raceway ponds near a municipal wastewater plant in Mérida, Spain: 10,000 m² / approximately 3,000 m³ and 5,000 m² / approximately 1,250 m³. The dominant organism was *Micractinium pusillum* in a sewage-derived phytoplankton/bacterial consortium. The reported mid-August 2021 trial included:
- wastewater inlet/outlet COD, nitrogen and phosphorus concentrations and removal percentages;
- flow rates of approximately 25 m³/h and 10 m³/h to the two ponds;
- in-situ PAR, fluorescence-derived relative electron transport rate, pH, temperature and dissolved oxygen;
- ex-situ Clark-electrode photosynthetic oxygen evolution and dark respiration as functions of irradiance;
- published productivity estimates around 15–25 g dry weight m⁻² day⁻¹.

### Why this is important

Unlike most of the discovered algal sources, this paper reports direct oxygen evolution rates from a Clark-type oxygen electrode, alongside inlet/outlet nutrient measurements and large-scale pond DO behaviour. It can support an external process-analogue check for the oxygen-production submodel and help compare nutrient removal with biomass productivity.

### Hard limitations

- This is a two-pond, short trial with a mixed wastewater-derived community, not a controlled single-strain experiment.
- DO supersaturation (reported up to approximately 380% in the pond) is a state observation affected by production, respiration and atmospheric gas transfer; it is not an oxygen-production rate.
- Ex-situ Clark-electrode rates are a separate measurement, normalized to chlorophyll and reported from light-response curves. Do not mix them with in-situ DO.
- The paper states rETR is relative and suitable for comparison within the same trial/unit, not an absolute photosynthetic electron flux.
- Nutrient inlet/outlet samples and flow can support a limited removal estimate, but the article's averages are not a complete time-resolved N/P balance.
- Values digitized from published tables/figures need transcription uncertainty and explicit table/figure/page provenance. Do not fabricate point-level raw observations from plotted curves.

### First permitted analysis

Create a small article-derived table with the two pond geometries/flow rates, inlet/outlet COD/N/P values, reported removal percentages, and the six time-of-day DO/temperature/pH observations from Table 2. Separately capture the published oxygen-evolution and respiration ranges with their units and measurement method. Keep article-transcribed data under a different evidence class from raw provider CSVs.

Queue addition: `MDPI-BIOLOGY-2022-1380-MICROALGAE-WW-OXYGEN-NP` (DATA-052). No raw dataset retrieval or digitization has been performed yet.

Sources:
- [Full open-access article, CC BY 4.0](https://www.mdpi.com/2079-7737/11/10/1380)
- [PubMed record](https://pubmed.ncbi.nlm.nih.gov/36290287/)


### Article-table transcription completed — with one QC flag

Four CSV artifacts and a README have now been committed under `data/research/article_derived/MDPI_Biology_2022_1380/`. The transcribed tables retain the paper's published values and measurement context. They are explicitly classified as article-table transcriptions, not raw data.

An arithmetic check recomputed removal from the displayed inlet/outlet concentrations using `(inlet - outlet) / inlet × 100`. Five of six comparisons reproduce the paper's stated removal percentage within rounding. **RWP2 COD is the exception:** the displayed concentrations (550 to 73 mg/L) imply approximately 86.7% removal, while Table 1 reports 85%. Both source values are preserved; the discrepancy is flagged for review rather than silently corrected. Unrounded underlying values may explain it, but that is not established.

Files:
- `data/research/article_derived/MDPI_Biology_2022_1380/pond_inlet_outlet_nutrients.csv`
- `data/research/article_derived/MDPI_Biology_2022_1380/pond_diurnal_DO_temperature_pH.csv`
- `data/research/article_derived/MDPI_Biology_2022_1380/nutrient_removal_reconciliation.csv`
- `data/research/article_derived/MDPI_Biology_2022_1380/README.md`

No raw sensor files were obtained, no continuous time series was synthesized, and no oxygen production model was calibrated from this paper.


### NASA crop-report access audit

The NTRS access pages were checked directly. The wheat metadata record (19970020087) and its alternate catalogue record (20040090219) both state that no downloads are available. The soybean record (19980137405) lists `19980137405.pdf` as a downloadable file and says public use is permitted. Therefore wheat remains a metadata-only literature lead until an accessible copy is sourced; soybean is the first digitization candidate, pending actual PDF retrieval and checksum. Do not treat the wheat record as an accessible raw dataset.


## Sixth discovery pass — NASA KSC closed-chamber crop resource outputs

A substantially stronger crop-side systems source was found: **Wheeler et al., NASA/TM-2003-211184, *Crop Production for Advanced Life Support Systems — Observations From the Kennedy Space Center Breadboard Project*.** [NASA NTRS record 20030032422](https://ntrs.nasa.gov/citations/20030032422); [NASA PDF](https://ntrs.nasa.gov/api/citations/20030032422/downloads/20030032422.pdf). NASA identifies the report as public and states “Work of the US Gov. Public Use Permitted.”

This report summarizes KSC Biomass Production Chamber trials from the 1985–2002 period. The BPC was an atmospherically closed 113 m³ chamber with approximately 20 m² crop area, NFT hydroponics and enriched CO₂ (typically 1,000 or 1,200 µmol/mol). It includes wheat, soybean, lettuce, potato and tomato crop trials.

### Why this is a high-value GAIAGENESIS source

The report brings crop biomass, edible biomass, PAR, nutrient/acid replenishment, water collection, and atmosphere-related outputs into one experimental programme. Table 6 reports crop-trial totals for total/edible biomass, estimated CO₂ fixed, estimated O₂ produced and condensate water collected. Table 7 gives PAR and biomass productivity/radiation-use efficiency. Table 9 gives water, cation replenishment and acid-addition rates. Figures 10–16 separately present whole-stand CO₂ exchange/respiration and light-response behaviour.

### Critical measurement distinction

Table 6 explicitly says CO₂ fixed and O₂ produced are **estimated from total biomass and tissue carbon content**. They are not direct gas-exchange measurements. The report separately describes whole-chamber CO₂ concentration-change measurements under closed-system conditions. Those figures are direct chamber-level gas-exchange evidence, but their plotted points must be digitized with uncertainty and must not be conflated with the biomass-derived estimates.

The report also warns that:
- BPC studies varied in chamber coverage, crop duration, lighting, recycled-nutrient treatments and mixed-crop arrangements;
- some water totals were estimated/interpolated due to missing data;
- one wheat trial ended early and has a non-numeric edible biomass entry;
- the 418-day potato run involved successive generations and should not be treated as one ordinary single-cycle crop.

### Table transcriptions

Tables 6, 7 and 9 have been transcribed from the public report text into article-derived CSVs under `data/research/article_derived/NASA_TM_2003_211184/`. The transcriptions preserve experiment IDs and footnotes, blank values where the source is non-numeric, and source-reported aggregate totals. They are not raw sensor records.

Queue addition: `NASA-TM-2003-211184-KSC-BPC-CROP-OUTPUTS` (DATA-053). This is now the highest-priority crop-side systems analogue for checking whether GAIAGENESIS keeps biomass, water, nutrient replenishment and gas-derived quantities distinct.


### NASA BPC table transcription and arithmetic check

The NASA report tables have now been transcribed into five committed artifacts under `data/research/article_derived/NASA_TM_2003_211184/`:
- Table 6: crop trial totals and life-support outputs;
- Table 7: daily PAR, biomass/edible biomass productivity and radiation-use efficiency;
- Table 9: crop-average water use, cation replenishment and acid addition;
- a README preserving system context and all table footnotes;
- a Table 6 total reconciliation.

The row sums reproduce the report's totals to rounding for operating days, biomass, edible biomass, biomass-derived CO2 and O2. The transcribed water-condensate rows sum to **149,399 kg**, while the source total row states **149,390 kg** (9 kg difference). This is flagged for review; the source total and row values are both preserved. Some water values are explicitly estimated/interpolated in the report, so the discrepancy is not silently "fixed."

The source also gives a critical methodological separation: Table 6 CO2 fixed/O2 produced are calculated from biomass carbon content, while Figures 10–16 separately report whole-chamber CO2 exchange and respiration measurements. These must remain distinct evidence channels.


The admission queue now contains **33 unique candidate records**. The NASA BPC transcription is complete at the published-table level; no original sensor exports were recovered, and the plotted gas-exchange figures remain a separate future digitization task.


## Seventh discovery pass — NASA crop-residue mineralization and nutrient recovery

This pass identified four connected KSC resource-recovery sources and one detailed process paper:

1. **Finger & Strayer (1994), NASA-CR-202467 / SAE-TP-941501**, [NTRS 19970001749](https://ntrs.nasa.gov/citations/19970001749). Three intermediate-scale 8 L aerobic CSTRs treated inedible crop residues. The source describes pH, temperature, aeration flow, DO and headspace CO2 monitoring at 5-minute intervals. Eight short runs varied culture replacement (1/8 vs 1/4 per day), wheat residue loading (20 vs 40 g dry weight/day), and solids recycling. Table 1 reports dry-weight loss and carbon mineralized to CO2-C; Table II compares mineral concentrations in bioreactor effluent, aqueous leachate and Hoagland solution. The paper reports kLa values 0.007–0.014 s⁻¹, 35-second mixing time, and successful 76-day wheat nutrient-replenishment support. **Table 1, Table II and the operating envelope have been transcribed** under `data/research/article_derived/NASA_I_SAB_1994/`.
2. **Garland (1992), NASA-TM-107557**, [NTRS 19930008922](https://ntrs.nasa.gov/citations/19930008922). Water leaching of inedible wheat, potato and soybean residues. The abstract reports dry-mass solubilization of 43%, 52% and 29%, respectively, and estimates that direct leachate could supply 40–90% of wheat nutrient demand and 20–50% for soybean/potato. It also warns that soluble organics can be phytotoxic. PDF listed; detailed table extraction pending.
3. **Mackowiak et al. (1996), Acta Horticulturae 440**, [NTRS 20040089205](https://ntrs.nasa.gov/citations/20040089205), DOI 10.17660/ActaHortic.1996.440.4. Metadata describes wheat/potato nutrient budgets and successful use of aerobic bioreactor effluents with 1–8 day retention times; effluent supplied at least half of crop elemental mass needs. NTRS lists no download; full text access needed.
4. **Strayer et al. (1997), three-stage anaerobic/aerobic/nitrification train**, [NTRS 19990014243](https://ntrs.nasa.gov/citations/19990014243), DOI 10.1016/S0273-1177(97)00934-4. Potato residue was treated through an 8 L anaerobic digester (8-day HRT), 2 L yeast biomass vessel (2-day HRT), and 0.5 L nitrifier reactor (2-day HRT). The abstract reports 33% dry-mass loss in stage one and yeast biomass up to 8% of residue feed. Ammonium was converted back to nitrate in stage three; nitrogen loss to denitrification/volatilization remained partly unaccounted. NTRS lists no download.

### Why these sources matter to GAIAGENESIS

They establish a credible *crop-residue → microbial processing → mineral-bearing effluent + CO2 + microbial biomass → crop nutrient replenishment* process chain. This is directly relevant to the resource-processing layer, and it demonstrates why the project should not model the algal loop as an isolated photobioreactor.

### I-SAB transcription checks and limits

- Table 1 is an eight-run process-variable comparison, not a demonstrated replicated factorial design.
- The paper explicitly warns that dry-weight loss confounds un-decomposed plant solids, microbial biomass and mineral release; it is not a pure biodegradation rate.
- Table II reports concentrations (ppm), not recovered total nutrient masses. Recovery fractions require effluent/leachate volumes and initial residue inventories.
- Effluent NO3-N is 145% of the leachate concentration, likely influenced by nitric acid pH control; do not interpret this as greater crop-residue nitrogen recovery.
- The paper's printed dynamic gassing-out equation appears to omit the conventional negative sign in `ln(1-C/C*) = -kLa·t`. This needs a source-method check before using it to fit a transfer coefficient.
- The 5-minute logger streams are described, but no raw logger export is attached to the public report. Only summary tables and method descriptions are currently available.
- The PDF includes an SAE copyright notice; verify reuse terms before redistributing source material.

Queue now contains **37 unique candidate records**. The I-SAB source has four committed transcription artifacts; no raw 5-minute logs have been retrieved.


The NASA-TM-107557 leaching abstract values have also been transcribed to `data/research/article_derived/NASA_TM_107557/`. The three crop rows preserve dry-mass solubilization and the broad reported nutrient-demand supply ranges. This is explicitly an abstract-derived summary, not a full table extraction or element-specific mass balance.


### I-SAB descriptive analysis and transcription QC

Two additional QC artifacts have been added:
- `table1_marginal_effects_descriptive.csv` summarizes marginal means across the eight reported runs. The 20 gDW/day loading group has a mean carbon-to-CO2-C conversion of 45.75%, versus 26.50% for 40 gDW/day; the 1/8/day replacement group averages 38.00% versus 34.25% for 1/4/day; solids recycling has little marginal difference (36.75% without vs 35.50% with recycle). These are **descriptive only**: one run per combination, no error estimates, and interactions cannot be separated from residual variation.
- `table2_ratio_reconciliation.csv` recomputes effluent/leachate and effluent/Hoagland ratios from displayed concentrations. Most reproduce within rounding; PO4-P effluent/leachate is the exception (40/42 implies 95.2%, while the report prints 94%). Both values are preserved and flagged.

The result is a more defensible process-level evidence packet: experimental factors, measured/derived outputs, mineral concentrations, reactor operating envelope, and explicit QC. It is not a full nutrient recovery balance because total liquid volumes, residue elemental inventory, and complete run-by-run mass flows are not available in the published tables.


## Eighth discovery pass — NASA-TM-113078 nutrient recovery and crop response

A detailed, public NTRS PDF was inspected: Garland, Mackowiak & Sager (1993), [NASA-TM-113078 / SAE-TP-932173, NTRS 19980007456](https://ntrs.nasa.gov/citations/19980007456). The study compares water leaching and acid-reconstituted ash from inedible wheat, potato and soybean residues, then evaluates nutrient solutions and crop growth.

Four tables have now been transcribed under `data/research/article_derived/NASA_TM_113078/`:

- **Table 1:** percentage of each nutrient concentration in replenishment solution supplied by leachate or ash in benchtop and controlled-environment studies.
- **Table 2:** crop-specific P/K/Ca/Mg/Mn/Fe/Cu/Zn recovery by leaching, ash reconstituted in water, and ash reconstituted in 5% HNO3. The source reports means and standard deviations for **three replicates**.
- **Table 3:** wheat shoot, seed and root dry mass and source-reported harvest index for modified Hoagland versus wheat-leachate solution (three replicates, SD retained).
- **Table 4:** nutrient solution setpoints and straw elemental composition for MH, AB and LB treatments.

### Critical findings for resource-cycle architecture

- Nitrogen recovery is **not measured** because the residue biomass was not analyzed for nitrogen. Do not infer it from nitrate concentration.
- Recovery is strongly element- and crop-specific. Leaching recovers most K and Mg well, but Ca and Fe are often much lower; acid-reconstituted ash improves recovery of several elements.
- The leachate-based solution has substantial organic loading. In the long-term controlled-environment study, leachate wheat biomass was approximately 80% of the modified Hoagland treatment; organic carbon accumulated when leachate addition exceeded microbial degradation capacity.
- Biological pretreatment improved seedling root length in the reported assays, supporting a separate organic-conditioning stage before recovered nutrients enter crop hydroponics.
- Nutrient solutions were supplemented with reagent salts where recycled sources did not reach the target composition. This is partial recycling, not a fully closed loop.
- The source's extracted Table 3 harvest-index definition appears inconsistent with the reported 38% value; the transcribed CSV preserves the source-reported value and flags the definition for visual verification.

This is a direct, replicated nutrient-recovery dataset at the element/treatment level, but not a complete mass balance and not an algae-specific recovery model. The PDF contains SAE copyright text despite NTRS public-use metadata; verify reuse rights before redistributing the paper.

Queue total: **38 unique candidate records**. This report now includes both abstract-only and detailed table-level residue-recovery sources; they remain separate records.


## Ninth discovery pass — complete ATP3 UFS campaign coverage and a yearlong wastewater benchmark

### UFS-3 and UFS-5 complete the ATP3 campaign sequence

Two additional public NREL campaigns were confirmed and added to the admission queue:

- **UFS-3** — [Data.gov record](https://catalog.data.gov/dataset/unified-field-study-3-ufs-3), OpenEI submission 694, June–September 2014. Two separate strain arms: *Nannochloropsis oceanica* KA32 and *Chlorella vulgaris* LRB-AZ-1201. The catalogue lists 25 resources: 13 CSV files, 7 definition PDFs, four reference links and a landing page. It compares three harvests/week with multiple dilution rates against one harvest/week with one dilution rate. CC BY 4.0.
- **UFS-5** — [Data.gov record](https://catalog.data.gov/dataset/unified-field-study-5-ufs-5), OpenEI submission 704, December 2014–March 2015. The same two separate strain arms and harvest/dilution comparison, with winter operating conditions. It also lists 25 resources (13 CSVs + 7 definition PDFs + 5 reference/landing resources). CC BY 4.0.

The UFS family is now represented from UFS-1 through UFS-6. This is a coherent multi-campaign evidence family, but **not one pooled experiment**:
- UFS-1 is the six-site operational protocol run-through and has no harvests.
- UFS-2 is the KA32 April–May 2014 campaign with 14 downloadable files (17.15 MB).
- UFS-3/4/5 compare KA32 and LRB-AZ-1201 across separate strain-specific datasets and harvest/dilution strategies.
- UFS-6 contains two distinct experimental parts: Chlorella dilution-rate comparison (0.11 vs 0.214 day⁻¹), followed by Nannochloropsis nitrogen-source experiments.

All UFS campaigns are outdoor pond analogues. Preserve site, pond, strain, season, harvest event, treatment and campaign identity. PAR is reported as connected to only one pond; compositional technical replicates are averaged and some values are missing after QC. Provider-derived N/P supplied/utilized/efficiency metrics must be independently audited before model use.

### Vaz et al. (2026) — yearlong pilot-scale nutrient mass-balance benchmark

A recent paper provides a strong *published benchmark*, but **not a retrievable dataset**: Vaz et al., DOI [10.1016/j.jwpe.2026.110130](https://doi.org/10.1016/j.jwpe.2026.110130), [repository full text](https://scholar.tecnico.ulisboa.pt/api/records/mXKPWo5FgDrrDvDwNYYxSQVxAYygPRShaRPL/file/a13045e0-3fb2-11f1-833a-e113ec58428e). The article is CC BY-NC-ND; the authors state that the underlying data are confidential, so no derivative data tables are created here.

The 2024 study operated two outdoor raceway systems (5 m², 700 L each) across 13 seasonal experiments and HRTs of 7, 5.5, 4 and 3 days. It measured dissolved nitrogen species (NO₃, NH₄, TN), phosphorus (PO₄, TP), carbon pools (TIC, TOC, TC), biomass dry weight and elemental composition (C/N/P), and 15-minute pH/DO/temperature plus weather/PAR. The article reports mass-balance methods and seasonal nutrient-removal/productivity outcomes, including maximum N and P removal rates around 0.90 and 0.65 g m⁻² d⁻¹ and biomass productivity up to about 19 g m⁻² d⁻¹.

Important design limits:
- HRT 7-day control was always operated in RW1; alternative HRTs were operated in RW2. Reactor identity and HRT are therefore not fully separable.
- Biomass dry-weight replication was absent before 1 March 2024; analytical replicates are not independent reactor replicates.
- The indigenous mixed consortium and outdoor raceways are not target-strain or underwater PBR calibration.
- Carbon pools were measured, but CO₂/O₂ gas flux was not directly measured; mass-balance residuals must not be relabelled as gas exchange.
- Because raw data are confidential and the licence is ND, use published aggregate values only as an external plausibility benchmark.

The admission queue now contains **41 unique records**. The ATP3 UFS family is a priority for selective raw acquisition; Vaz et al. remains literature-only until the authors release data.


## UFS-2 acquisition and first profile receipt

The UFS-2 OpenEI submission 689 package has now been retrieved by the GitHub research workflow: 14 files (7 CSVs + 7 definition PDFs), 17,983,321 bytes. All local SHA-256 checks pass; no per-file provider checksums were published. The data are stored at data/raw/research/OPENEI-689/ and registered as NREL-ATP3-UFS2-KA32.

The generated profile is at data/processed/research/atp3-ufs2/quality_report.md and quality_report.json. Status: PROFILED_NOT_CALIBRATED.

Key measured checks:
- 326/326 harvest events join to summary records using site/source/batch/pond/date/treatment/harvest.
- Harvest AFDW mass identity passes with maximum residual 7.39e-13 g.
- 212/212 composition records join by Tracking.ID; 27 summary tracking IDs have no composition record.
- The summary file contains 19,030 fully blank records and 12 exact duplicate rows; instrumentation contains 352 exact duplicate rows.
- PAR is missing in 85.09% of instrumentation records. Conductivity scale is suspect; do not silently rescale.
- Provider nitrate/phosphorus efficiency formulas reproduce within 0.05 percentage points, but nutrient supplied/utilized masses have not been independently reconstructed.

The raw package is an open-pond KA32 process analogue, not a closed nutrient balance, direct gas-flux dataset or underwater PBR validation. UFS-3 and UFS-5 are the next raw acquisition priorities.
