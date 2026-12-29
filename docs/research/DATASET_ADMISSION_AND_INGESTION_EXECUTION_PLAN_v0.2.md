# Dataset Admission & Ingestion Execution Plan v0.2
**Prepared:** 2026-12-29  
**Branch:** `feature/chapter-15-monorepo-foundation`  
**Status:** supervisory execution plan; ATP3 UFS-2 raw acquisition and first QA profile are complete. UFS-2 remains PROFILED_NOT_CALIBRATED; no newly acquired dataset is calibrated or validated.

## 1. Executive correction and decision

A deeper source audit found two important corrections to the earlier discovery expansion:

1. **Mendeley PCC 7942 chemical-modulator record `10.17632/h5cp7s67h2.2`: metadata-only at present.** Mendeley’s version comparison explicitly reports “Files not available for this dataset” for both versions. The record describes preliminary work, but the actual data files are not available through the public record inspected. Keep it as a literature/discovery lead only; do not schedule an importer or claim usable measurements until the contributor supplies files or the repository changes.
2. **PCC 7942 circadian metabolomics has a better accessible companion source than the MassIVE record alone.** PNNL DataHub DOI `10.25584/2510499` states that processed targeted sucrose quantification files and supporting metadata are openly downloadable under CC BY 4.0. MassIVE accession `MSV000096722` is the linked primary GC-MS source and is labelled Partial Public, with an incomplete file inventory in the public page. Prefer the PNNL DataHub package for the first processed-data ingestion; treat MassIVE as a separate raw-data retrieval attempt. Do not imply MassIVE raw files are confirmed downloaded.

The current six BCO-DMO Series 4A datasets already have an allow-listed downloader, retrieval manifest, recorded byte counts and SHA-256 values, and an existing analysis module. Their raw files are present in the repository tree. This is **retrieval provenance**, not yet independent validation or proof that every raw file has been re-downloaded and re-hashed in the current working environment.

## 2. Repository baseline inspected

Existing implementation:
- `data/research_dataset_catalog.json`: strict six-record BCO-DMO allow-list.
- `data/research_source_registry.json`: provenance records for the six BCO-DMO Series 4A datasets and ATP3 UFS-2.
- `data/raw/research/retrieval_manifest.json`: BCO-DMO source-file records plus 14 ATP3 UFS-2 files with local SHA-256 values and byte counts.
- `src/gaiagenesis/research/dataset_ingestion.py`: byte-preserving downloader, allow-listed HTTPS hosts, redirect checks, 10 MiB per-file default limit, no-overwrite behavior and SHA-256 manifest verification.
- `src/gaiagenesis/research/bcodmo_series4a.py`: Series 4A inspection, growth-rate derivation, LC3 quantum-yield processing and exploratory response fit.
- CLI commands include `datasets list|fetch|verify|analyze-series4a|fetch-openei-ufs2|analyze-openei-ufs2`.
- Tests include `tests/test_bcodmo_series4a.py` and adapter/provenance tests.

### Reproduce the existing baseline (from repository root; Python 3.12 or 3.13)

```bash
python -m gaiagenesis.cli.main datasets list
python -m gaiagenesis.cli.main datasets verify
python -m gaiagenesis.cli.main datasets analyze-series4a
python -m pytest -q
```

If the installed package is required, first use the repository's documented editable install. Record the exact commit SHA, Python version, OS, command, exit code and complete test summary. Do not copy historical test counts into a new run receipt.

### Existing downloader boundary

Provider hosts are now allow-listed per provider-specific adapter (BCO-DMO, OpenEI UFS-2, Zenodo and Figshare). Do not widen host access casually. Add each new provider through a provider-specific adapter with:
- exact API/download endpoint allow-list;
- version-pinned metadata capture;
- response-size limits and timeouts;
- safe redirect policy;
- immutable raw storage and checksums;
- explicit licence/attribution metadata;
- no overwrite and no silent fallback;
- contract tests for malformed metadata, redirects, oversized files and checksum mismatch.

Do not weaken the existing BCO-DMO downloader's host restrictions to make other providers work.

## 3. Dataset-by-dataset admission decisions

### A. BCO-DMO Series 4A — six files
**Status:** `RETRIEVED_RAW_UNMODIFIED_REPORTED`; rerun verification before a new calibration run.  
**Organism:** `Synechococcus elongatus` CCMP1629.  
**Licence:** CC BY 4.0.  
**Scope:** the six records are from Series 4A and must be joined only by verified experimental identifiers (treatment, tube, phase, day and other source-defined keys), never row order.

| ID | File | Main measured content | First permitted use |
|---|---|---|---|
| 807402 | `4A_CHN_Chl.csv` | Chlorophyll, POC, PON | Cellular C/N and chlorophyll response |
| 807026 | `4A_nuts.csv` | Nitrate, phosphate | Measured nutrient concentration response |
| 807010 | `4A_DIC.csv` | DIC | Carbonate-system observation with metadata |
| 806998 | `4A_pH.csv` | pH | Paired pH context; not speciation alone |
| 808174 | `4a_photophys_raw.csv` | LC3 raw fluorescence | Reproduce documented fluorescence-derived quantum yields |
| 807327 | `4A_size_abund.csv` | Cell abundance and size | Cell abundance/size response; biomass only with validated conversion |

**Admission checks still required:** run the CLI verification; compare manifest bytes/hash with actual local files; inspect metadata headers, units, detection limits, treatment identifiers and replicate structure; quantify unmatched joins; review the existing first-fit report and ensure holdout split is by independent tube/experimental unit. The existing growth-rate model has a synthetic test fixture; synthetic tests establish software behavior only.

**Hard boundary:** CCMP1629 is not PCC 7942. Do not use these fitted parameters as PCC 7942 calibration. Do not derive O2 evolution, gas transfer, crop nutrient uptake or closed-loop flux from POC/PON, pH, DIC or fluorescence alone.

### B. PCC 7942 circadian metabolomics — PNNL DataHub
- **Primary processed package:** DOI `10.25584/2510499`, PNNL DataHub dataset PB-DP5.
- **Primary biological match:** `Synechococcus elongatus` PCC 7942.
- **Reported data:** targeted extracellular sucrose quantification; samples collected at 0, 0.5, 1, 2, 4, 6 and 8 hours after light-dark entrainment / transition to constant light.
- **Licence:** CC BY 4.0 according to PNNL DataHub.
- **Admission:** `PENDING_FILE_DOWNLOAD_AND_METADATA_QC`.
- **Use:** strain-matched carbon-partitioning / extracellular sucrose time-course evidence; useful to investigate circadian timing and product secretion. It may support PCC 7942 model hypotheses and time-dependent priors.
- **Not supported:** complete biomass trajectory, net carbon fixation, oxygen production, gas-transfer coefficient, nutrient uptake or whole-system carbon balance from sucrose alone.
- **Acquisition order:** download the processed PNNL package and all supporting metadata; record package version/update date, filenames, byte sizes, SHA-256, licence and citation. Then separately attempt the linked MassIVE primary files. Do not overwrite processed values with reprocessed raw values; store both as distinct provenance branches.
- **Sources:** https://data.pnnl.gov/group/nodes/dataset/34148 ; https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096722 ; DOI https://doi.org/10.25584/2510499

### C. PCC 7942 circadian transcriptomics — GEO GSE288532
- **Source:** NCBI GEO series GSE288532, linked by PNNL DataHub dataset PB-DP3.
- **Organism:** `Synechococcus elongatus` PCC 7942.
- **Reported content:** RNA-seq expression profiling for circadian regulation and carbon partitioning; public since 2025-03-13.
- **Admission:** `PENDING_GEO_METADATA_AND_RAW_FILE_AUDIT`.
- **Use:** transcript-level temporal context and mechanistic hypothesis generation for circadian regulation; can help map gene expression to KaiABC-related hypotheses if sample annotations and gene identifiers are reconciled.
- **Not supported:** direct metabolic flux or protein activity inference from transcript abundance alone. Do not turn RNA-seq expression into kinetic rate parameters without a justified mechanistic model and independent measurements.
- **Acquisition:** capture GEO series matrix, sample metadata, supplementary files and raw-read links (if present); preserve SRA/GEO accession identifiers, platform/library details, biological replicate and time-point annotations. Keep raw reads, processed counts and derived expression matrices separate.
- **Source:** https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE288532 ; PNNL record https://data.pnnl.gov/group/nodes/dataset/34147

### D. Bubble-column PBR process analogue — Mendeley c7f34t83pd version 3
- **DOI:** `10.17632/c7f34t83pd.3`; version 3, 2025-07-07.
- **Organism:** `Verrucodesmus verrucosus`, not either target GAIAGENESIS cyanobacterial strain.
- **Reported design:** 2.25 L bubble-column reactor, BG-11, 2,000 lux, 12:12 light:dark, 12-day cultivation, pH 7–9; 1,080 records; dry biomass and sensor measurements including irradiance, temperature, pH, nitrate, DO, gaseous O2, gaseous CO2 and conductivity.
- **Licence:** CC BY 4.0 according to Mendeley.
- **Admission:** `PENDING_VERSION_3_FILE_INVENTORY_AND_RAW_VS_PROCESSED_REVIEW`.
- **Use:** process-data importer, time-series QA, sensor-variable schema, data visualization, exploratory process analogue and instrumentation requirements.
- **Prohibited:** species-specific calibration of PCC 7942 or CCMP1629; validation of flat-panel reactor geometry; direct use of 2,000 lux as PAR without spectral/photometric conversion evidence; treating interpolated or preprocessed rows as raw measurements.
- **Next:** retrieve version 3 file inventory and licence text, then download files, compute SHA-256 and compare original versus processed values. Preserve the version identifier.
- **Source:** https://data.mendeley.com/datasets/c7f34t83pd/3

### E. Mendeley PCC 7942 chemical-modulator record — HOLD
- **DOI:** `10.17632/h5cp7s67h2.2`.
- **Licence:** CC BY 4.0 metadata.
- **Critical source finding:** Mendeley version comparison explicitly states that files are not available for this dataset. The record describes preliminary chemical-modulator biomass/productivity work but does not currently provide public data files through the inspected record.
- **Admission:** `METADATA_ONLY_NO_DATA_FILES`.
- **Action:** retain citation as a literature lead only. No importer, calibration, fitting or quantitative claim. Recheck only if a contributor-supplied archive or newly released file appears.
- **Source:** https://data.mendeley.com/datasets/compare/h5cp7s67h2

### F. Lettuce NFT dataset — Zenodo DOI 10.5281/zenodo.16912088
- **Crop:** butterhead lettuce, `Lactuca sativa` var. capitata.
- **Licence:** CC BY 4.0 on the Aalto/Zenodo record.
- **Reported content:** canopy RGB imagery, labelled individual lettuce heads, repeated environmental/nutrient-solution observations and fresh biomass. One cultivation cycle.
- **Admission:** `PENDING_ZENODO_RECORD_FILE_INVENTORY_AND_CHECKSUMS`.
- **Use:** crop growth trajectory, plant-level repeated measures, environmental response and image-derived canopy feature development.
- **Limits:** one cycle does not establish cultivar/site generality; EC is not ion-specific uptake; fresh biomass is not dry biomass unless moisture content is measured. Preserve individual plant IDs and image-to-plant joins.
- **Next:** retrieve exact Zenodo record JSON, file inventory, version, creators, publication date and licence; download only required files; checksum each file; inspect time-zone, sample interval, plant IDs, biomass basis and image labels.
- **Source:** https://doi.org/10.5281/zenodo.16912088 ; https://research.aalto.fi/en/datasets/lettuce-dataset-with-rgb-canopy-images-biomass-nutrient-solution-/

### G. USDA Ag Data Commons Bibb lettuce NPK dataset
- **DOI:** `10.15482/USDA/ADC/28801286.v1`.
- **Crop:** Bibb lettuce, hydroponic, N/P/K limitation treatments.
- **Licence:** CC0 1.0 as recorded in the existing candidate registry; verify canonical repository metadata at retrieval.
- **Reported file inventory:** NLM dataset catalogue describes 18 files, including 16 base workbooks and two cross-treatment summary workbooks.
- **Admission:** `PENDING_CANONICAL_FILE_INVENTORY_AND_REPLICATE_AUDIT`.
- **Use:** NPK-limitation growth and elemental response. This is a high-value crop dataset because the description includes detailed elemental analysis.
- **Limits:** preserve plant, treatment, biological replicate and pseudo-replicate levels. Some workbooks contain preliminary transformations and linked formulas; preserve originals and inspect formula dependencies. Do not count technical/pseudo-replicates as independent biological units.
- **Next:** resolve canonical Ag Data Commons record and file download endpoints; obtain all 18 files plus README/methods; checksum each; inventory worksheets/formulas; build a data dictionary before any parser.
- **Source:** https://agdatacommons.nal.usda.gov/articles/dataset/Hydroponic_Cultivation_of_Bibb_Lettuce_in_Nitrogen_Phosphorus_Potassium_NPK_-Limited_Conditions/28801286 ; NLM catalogue https://datasetcatalog.nlm.nih.gov/dataset?q=0000631804

### H. Separate Bibb lettuce validation dataset
- **DOI:** `10.15482/USDA/ADC/29646779`.
- **Use:** potential independent validation dataset.
- **Admission:** `PENDING_VERSION_LICENCE_AND_INDEPENDENCE_REVIEW`.
- **Next:** retrieve canonical record and full file list; compare study design, plants, cultivation cycle, data provenance and source files against dataset G. It is validation only if it is genuinely independent at the experimental campaign/batch level. A related workbook or alternate export is not independent validation.
- **Related paper:** DOI `10.3390/agriculture15181927` identifies both USDA datasets as source data and a separate Figshare Python modelling script DOI `10.6084/m9.figshare.29897459`. The script may be inspected for methodological reproducibility, not treated as experimental evidence.
- **Source:** https://doi.org/10.15482/USDA/ADC/29646779

### I. Kenya ASAL boundary data
These are environmental forcing and site-context sources, not crop/algae biological calibration data.

| Source | Intended variables | Admission / caveat |
|---|---|---|
| KAOP / KMD | Kenya observed/forecast weather and rainfall products | Product-specific export, station/grid, period, licence and provenance required; dashboard values alone are not a reproducible archive |
| CHIRPS | Gridded rainfall, drought/seasonality | Preserve version, pixel, temporal aggregation and uncertainty; rainfall only |
| NASA POWER | Solar and meteorological variables | Preserve original spatial resolution and UTC/LST; daily data cannot substantiate sub-hourly control dynamics |
| iSDAsoil | Soil properties and prediction uncertainty | API requires account/token; API documentation excludes water bodies and deserts, so check coordinate coverage before relying on it |

For the first generic ASAL profile, choose a named site only after supervision confirms the intended case-study location. Do not silently substitute the user's location for a project site. Keep weather source products separate and compare them rather than merging them into one supposedly observed truth series.

### J. ATP3 Unified Field Study 2 (UFS-2) — OpenEI submission 689

- **Status:** raw retrieved; profile complete; PROFILED_NOT_CALIBRATED.
- **Organism:** *Nannochloropsis oceanica* KA32.
- **Licence:** CC BY 4.0.
- **Retrieval:** 14 files (7 CSVs and 7 definition PDFs), 17,983,321 bytes. Every local SHA-256 and byte count is verified in data/raw/research/retrieval_manifest.json. OpenEI did not publish per-file provider checksums.
- **Profile:** data/processed/research/atp3-ufs2/quality_report.md and quality_report.json.

**Measured integrity results:**
- 326/326 harvest events join to summary records using site/source/batch/pond/date/treatment/harvest.
- AFDW harvest mass identity passes: mass = harvest volume × AFDW concentration; maximum residual 7.39e-13 g.
- 212/212 composition records join by Tracking.ID; 27 summary tracking IDs have no composition record. Site, strain, source and batch agree. Pond IDs require formatting normalization; the composition ExperimentID APR032104 differs from summary APR032014.
- Summary CSV contains 19,030 fully blank records and 12 exact duplicate rows; instrumentation contains 352 exact duplicate rows.
- Provider nitrate/phosphorus efficiency formulas reproduce within 0.05 percentage points, but primary nutrient supplied/utilized masses are not independently reconstructed.
- PAR is missing in 85.09% of instrumentation rows. Conductivity values range to 61,375.81 under the header mS/cm; preserve raw values pending unit resolution. DO and pH contain out-of-range values.
- NH4 concentration and OD680 are 100% missing. No direct CO2 gas flux or oxygen evolution flux is present.

**Permitted use:** exploratory KA32 open-pond harvest, operations, composition joins and sensor-QC module. Do not use as target-strain PBR calibration, closed nutrient-balance evidence or underwater validation.

## 4. Admission pipeline design

### Stage 0 — Discover and freeze
Capture canonical landing page, DOI/accession, exact version, creators, publisher, date, licence, file list, data dictionary, experimental design and retrieval timestamp. Save a metadata snapshot. If version or licence is ambiguous, stop.

### Stage 1 — Retrieve immutable raw
Use a provider-specific downloader. Save each original file in `data/raw/research/<provider>-<id>/`; preserve filename and archive structure. Never edit original files. Store file-level SHA-256, byte count, media type, source URL and retrieval time. Do not commit large binary data unless repository policy explicitly permits; workflow artifacts or external immutable archives may be preferable, but the Git repository remains the authoritative code/metadata source.

### Stage 2 — Profile without transforming
Generate a report containing:
- file/worksheet inventory and encoding;
- row/column counts;
- field names and metadata headers;
- units and detection-limit fields;
- missingness, duplicates and outlier flags (flags only, no silent deletion);
- timestamp range, timezone, cadence and light/dark phase;
- experimental units, biological and technical replicate keys;
- treatment, reactor, plant, batch and site identifiers;
- formulas and derived columns in spreadsheets;
- raw-versus-preprocessed status.

### Stage 3 — Create versioned derivative
Every transformation must be a deterministic script with pinned dependencies, declared exclusions and a derivative hash. Keep source row/worksheet identifiers. Record a data dictionary and transformation receipt.

### Stage 4 — Compatibility and gap assessment
Compare source variables to the canonical state vector and process compartments. For each variable assign exactly one:
- `DIRECT_MEASURED`
- `DERIVED_WITH_JUSTIFIED_EQUATION`
- `LITERATURE_PRIOR_ONLY`
- `PROCESS_ANALOGUE_ONLY`
- `SYNTHETIC_TEST_ONLY`
- `UNAVAILABLE`

No automatic promotion from concentration to flux. A flux derivation requires concentration, volume, interval, additions/removals, dilution/harvest, sampling losses and compartment definition as applicable.

### Stage 5 — Split and fit
Split by independent experimental unit/campaign/batch/site, not random rows. Repeated measurements from one plant/reactor must remain in one partition. Fit only the target organism/cultivar model. Report parameter identifiability, sensitivity, residuals by regime and uncertainty. Freeze model and analysis plan before independent validation.

### Stage 6 — Admit or reject
A human reviewer records decision, scope, evidence class, limitations and date. Only an approved mapping dossier may promote native outputs to the shared resource ledger.

## 5. Canonical data gaps the new sources do not solve

The current public dataset set does not yet establish a fully observed, synchronized algae–crop loop. Important missing or incomplete evidence includes:
- absolute algal O2 evolution and CO2 uptake under the target strain/reactor/irradiance regime;
- gas-transfer coefficients and headspace/liquid exchange;
- complete alkalinity/carbonate chemistry needed to interpret pH and DIC together;
- ion-specific crop N/P/K uptake fluxes with reservoir volume, additions, replenishment and harvest;
- crop dry-matter and water-content trajectories paired with fresh mass;
- water transpiration/condensation/recovery and actual system losses;
- matched, simultaneous measurements across algal and crop compartments under shared time base.

This is not a reason to invent values. It defines the smallest useful future experiment.

## 6. Recommended minimum measurement campaign

For a first controlled algae-process slice, record:
- strain identity and inoculum history;
- culture volume and reactor geometry;
- incident PAR (not lux alone), spectrum and light/dark schedule;
- temperature, pH, alkalinity and DIC;
- biomass dry weight and cell abundance;
- dissolved oxygen and calibrated off-gas O2/CO2;
- nitrate, nitrite, phosphate and medium additions;
- gas flow, pressure and sampling volume;
- exact timestamp, replicate, treatment and instrument calibration metadata.

For the crop slice, record:
- cultivar and plant IDs;
- fresh and dry biomass at defined intervals;
- reservoir volume and all make-up/withdrawal events;
- ion-specific NO3-N, NH4-N, PO4-P, K, Ca, Mg where feasible;
- pH, EC, solution temperature and dissolved oxygen;
- water additions, transpiration estimate, condensate and harvest;
- timestamps aligned to the algae system clock.

The two slices can only be coupled when the exchange is actually measured or derived from complete mass accounting. Otherwise they remain parallel validated component models with an exploratory interface.

## 7. Immediate implementation tickets

| Ticket | Deliverable | Acceptance evidence |
|---|---|---|
| DATA-020 | Re-run BCO-DMO baseline and verify all six raw hashes | CLI output, commit SHA, runtime, six exact hashes |
| DATA-021 | PNNL DataHub PB-DP5 provider adapter | exact metadata snapshot, file inventory, hashes, processed data dictionary |
| DATA-022 | MassIVE MSV000096722 raw-file access audit | file listing, access status, licence and exact hashes or explicit blocked status |
| DATA-023 | GEO GSE288532 metadata/series-matrix adapter | sample metadata, timepoint/replicate map, file checksums |
| DATA-024 | Mendeley PBR v3 adapter spike | versioned file list, checksums, raw/processed classification, schema profile |
| DATA-025 | Mendeley h5cp7s67h2 hold record | machine-readable metadata-only status; no downloader |
| DATA-026 | Zenodo lettuce record adapter | exact version/file list, checksums, plant/time data dictionary |
| DATA-027 | Figshare/Ag Data Commons adapter | retrieve 28801286 and 29646779; file inventory and replicate/independence review |
| DATA-028 | Evidence coverage matrix | canonical state/flux × source × evidence class × scope |
| DATA-029 | Provider-neutral ingestion contracts | redirect, size, checksum, version, licence, duplicate and no-overwrite tests |
| DATA-030 | Kenya ASAL forcing provider profiles | CHIRPS/NASA POWER/KAOP provenance, units, timestamps, spatial resolution, uncertainty |
| DATA-040 | ATP3 UFS-2 acquisition and first QA profile | COMPLETE: 14 files, SHA-256 manifest, 326/326 harvest joins, AFDW identity pass; nutrient closure pending |
| DATA-041 | UFS-2 nutrient accounting audit | Inspect whether dosing, volume, dilution, sampling and harvest terms independently reproduce source-reported N/P masses |
| DATA-060 | ATP3 UFS-3 acquisition | Separate KA32 and LRB-AZ-1201 arms; harvest/dilution schedule and site-grouped holdouts |
| DATA-061 | ATP3 UFS-5 acquisition | Separate strain arms; winter forcing and harvest/dilution schedule |
| DATA-062 | ATP3 UFS-4 acquisition | Autumn campaign; compare with UFS-3/5 without pooling strains |
| DATA-063 | ATP3 UFS-6 acquisition | Split Chlorella dilution and Nannochloropsis nitrogen-source experiments |
| DATA-064 | ATP3 UFS-1 protocol baseline | Six-site protocol/instrumentation comparability only; no harvest/productivity fit |

## 8. Supervisor's order of execution

1. **DATA-020:** retain the BCO-DMO baseline; rerun verification whenever its raw bytes or analysis code change.
2. **DATA-040 is complete:** UFS-2 is acquired and profiled. Proceed with **DATA-060 UFS-3 and DATA-061 UFS-5**, then UFS-4/UFS-6; keep strain, season, site and intervention partitions separate.
3. **DATA-041:** attempt the UFS-2 N/P accounting audit only if primary dosing, volume, dilution, sampling and harvest terms are present. Do not infer missing terms.
4. **DATA-021 and DATA-023:** PNNL PB-DP5 metabolomics and GEO transcriptomics remain high-priority PCC 7942 sources; keep endpoints separate.
5. **DATA-026 and DATA-027:** crop evidence with plant-level repeated measures and nutrient limitation.
6. **DATA-030:** construct the Kenya ASAL forcing bundle.
7. **DATA-028:** maintain the measured-data gap matrix before any coupled model calibration.
8. Keep DATA-022 pending if MassIVE file access is not actually public; do not block PB-DP5 processed data on it.

## 9. Release and evidence rules

- Dataset discovery is not dataset retrieval.
- Retrieval is not quality control.
- Quality control is not calibration.
- Calibration is not independent validation.
- A software test passing is not biological evidence.
- An upstream model running is not proof its output maps to a canonical resource flux.
- All results retain species, strain/cultivar, reactor, medium, boundary condition, time base, units and source version.
- No synthetic fixtures in calibration or validation.
- No parameter transfer between CCMP1629 and PCC 7942 without a documented transferability study.
- No merging into main or enabling shared-ledger mappings through this plan alone.

## 10. Source references
- BCO-DMO source records: https://www.bco-dmo.org/dataset/807402 ; https://www.bco-dmo.org/dataset/807026 ; https://www.bco-dmo.org/dataset/807010 ; https://www.bco-dmo.org/dataset/806998 ; https://www.bco-dmo.org/dataset/808174 ; https://www.bco-dmo.org/dataset/807327
- PNNL processed PCC 7942 metabolomics: https://data.pnnl.gov/group/nodes/dataset/34148 ; DOI https://doi.org/10.25584/2510499
- MassIVE primary metabolomics accession: https://massive.ucsd.edu/ProteoSAFe/dataset.jsp?accession=MSV000096722
- PNNL PCC 7942 transcriptomics: https://data.pnnl.gov/group/nodes/dataset/34147
- GEO GSE288532: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE288532
- Mendeley PBR process analogue: https://data.mendeley.com/datasets/c7f34t83pd/3
- Mendeley PCC 7942 chemical-modulator metadata-only record: https://data.mendeley.com/datasets/compare/h5cp7s67h2
- Zenodo/Aalto lettuce NFT: https://doi.org/10.5281/zenodo.16912088
- USDA Bibb NPK dataset: https://agdatacommons.nal.usda.gov/articles/dataset/Hydroponic_Cultivation_of_Bibb_Lettuce_in_Nitrogen_Phosphorus_Potassium_NPK_-Limited_Conditions/28801286
- USDA Bibb validation dataset: https://doi.org/10.15482/USDA/ADC/29646779
- Lettuce modelling paper and script reference: https://www.mdpi.com/2077-0472/15/18/1927
- NASA POWER daily API: https://power.larc.nasa.gov/docs/services/api/temporal/daily/
- iSDAsoil API documentation: https://www.isda-africa.com/isdasoil/developer/
- Kenya Agricultural Observatory Platform: https://kenya.agdatahub.ilri.org/
- CHIRPS: https://www.chc.ucsb.edu/data/chirps
- ATP3 UFS-2 Data.gov record: https://catalog.data.gov/dataset/unified-field-study-2-ufs-2
- ATP3 UFS-2 OpenEI submission: https://data.openei.org/submissions/689

**Updated decision:** ATP3 UFS-2 is the first new raw dataset acquired and profiled. The next algae-process acquisitions are UFS-3 and UFS-5, followed by UFS-4/UFS-6; PNNL PB-DP5 and GEO GSE288532 remain the highest-priority PCC 7942-specific sources. The Mendeley chemical-modulator dataset remains metadata-only because its files are unavailable. No acquired dataset is promoted to CALIBRATED or VALIDATED by retrieval or profile results.
