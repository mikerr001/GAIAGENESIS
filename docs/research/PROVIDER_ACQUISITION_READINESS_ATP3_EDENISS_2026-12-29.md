# Provider Acquisition Readiness — ATP3 UFS and EDEN ISS

**Prepared:** 2026-12-29  
**Branch:** `feature/chapter-15-monorepo-foundation`  
**Scope:** provider metadata, file inventory and retrieval engineering readiness. ATP3 UFS-2 is now retrieved and profiled; UFS-1/UFS-3/UFS-4/UFS-5/UFS-6 and EDEN ISS source archives remain pending. Previously retrieved BCO-DMO and selected lettuce source members are reverified by CI.

## Executive result

Three high-value sources now have a sufficiently concrete provider-level file inventory to prepare selective acquisition:

1. **ATP3 UFS-2** — 19 Data.gov catalogue entries; the canonical OpenEI landing page enumerates 14 downloadable files (7 data files + 7 definition PDFs), 17.15 MB total, CC BY 4.0. This distinction prevents treating reference links as downloadable data files. It is the leading algal resource-cycle analogue.
2. **ATP3 UFS-1** — 17 catalogue resources, same six-site *Nannochloropsis oceanica* KA32 framework. Critical correction: the provider says there were **no harvests** in UFS-1. Use it for site/operator/protocol comparability and instrumentation completeness, not biomass-yield response.
3. **EDEN ISS 2020 telemetry** — one 36.3 MB ZIP, provider MD5 `a16658d87da5f3d99cbd1c8e60f743e3`, containing 97 sensor CSVs plus unit dictionary and README. 5-minute cadence, 2020-01-01 through 2020-12-30. Zenodo lists CC BY 4.0.

## Retrieval attempt and blocker

The provider records and direct file URLs were inspected through public metadata pages. Direct raw-file acquisition was then attempted from the execution container for:
- EDEN ISS: `https://zenodo.org/records/11485183/files/edeniss2020.zip?download=1`
- UFS-2 harvest data: `https://data.openei.org/files/689/harvestdata.apr032014.ka32.csv`

Both attempts failed before an HTTP response because the execution container could not resolve external hostnames (DNS/network egress error). This is an execution-environment access blocker, **not evidence that the provider files are unavailable**. No partial download, raw file, byte count or SHA-256 was produced. Therefore both remain pending retrieval; do not update the raw retrieval manifest or mark either source as retrieved.

The existing downloader is intentionally restricted to BCO-DMO and signed S3 redirects. Do not weaken its host policy. Add provider-specific OpenEI and Zenodo acquisition profiles/adapters with tests before running bulk retrieval.

## ATP3 UFS-2 — provider inventory and capability

Canonical records: [Data.gov UFS-2](https://catalog.data.gov/dataset/unified-field-study-2-ufs-2) and [OpenEI submission 689](https://data.openei.org/submissions/689). Experiment: April–May 2014, *Nannochloropsis oceanica* KA32, inter-testbed biomass/lipid productivity and yield. OpenEI reports 14 downloadable files totalling 17.15 MB (7 data files and 7 definitions PDFs).

| Resource | Canonical provider file | Role |
|---|---|---|
| 1.2 Operation and harvest summary | `summary.combined.apr032014.ka32.csv` | Daily/harvest event context, pond depth, pH, salinity, temperature, N/P concentrations, N:P, algae concentration, OD680/OD750, operator comments, crash flag, provider-calculated nutrient/energy metrics |
| 2.2 Harvest data | `harvestdata.apr032014.ka32.csv` | Date, strain, batch, source, treatment, depth, harvest number, interval, volume, harvested amount, AFDW, crash flag |
| 5.2 Composition | `atp3ufs2composition.csv` | Lipid, protein and carbohydrate percentages on ash-free dry-weight basis; provider states technical replicates are averaged and some points are missing due to QC/data-collection failures |
| 3.2 Instrumentation | `instrumentation.apr032014.ka32.csv` | pH, ORP, pond temperature, conductivity, dissolved oxygen concentration/saturation, salinity and PAR |
| 3.4 Daily instrumentation | `instrumentation.daily.apr032014.ka32.csv` | Daily averaged process instrumentation |
| 4.2 Complete weather | `weather.apr032014.ka32.csv` | Air temperature, RH, global light intensity, precipitation, wind speed/direction |
| 4.4 Daily weather | `weather.daily.apr032014.ka32.csv` | Daily weather aggregates |
| 5.1, 2.1, 3.1, 3.3, 1.1, 4.1, 4.3 | PDF definitions | Units, variable definitions and method context |

Exact file URLs:
- `https://data.openei.org/files/689/summary.combined.apr032014.ka32.csv`
- `https://data.openei.org/files/689/harvestdata.apr032014.ka32.csv`
- `https://data.openei.org/files/689/atp3ufs2composition.csv`
- `https://data.openei.org/files/689/instrumentation.apr032014.ka32.csv`
- `https://data.openei.org/files/689/instrumentation.daily.apr032014.ka32.csv`
- `https://data.openei.org/files/689/weather.apr032014.ka32.csv`
- `https://data.openei.org/files/689/weather.daily.apr032014.ka32.csv`

### UFS-2 scientific capability gate

**Target capability:** independently reconstruct harvested biomass and process-level nutrient-use indicators across sites, and estimate which quantities are actually identifiable.

Required sequence:
1. Retrieve raw CSVs and every relevant definition PDF; checksum each file and preserve the original filenames.
2. Parse source IDs, site, pond, batch, strain, treatment, date, harvest number and physical sample IDs without collapsing them.
3. Reconcile operation/harvest summary against harvest-only data on stable source-defined keys; quantify unmatched and duplicate records.
4. Confirm mass units and whether harvested amount is wet, dry or another basis. Check AFDW concentration × harvest volume against harvested mass only where definitions make that equation valid.
5. Treat composition as technical-replicate-averaged data; do not manufacture technical replicate variance.
6. Reconstruct N/P inventory only if dosing/addition, volume, dilution, sampling and harvest removal are measured. The provider summary contains calculated total supplied/utilized/efficiency/demand fields; these are **provider-derived** until independently recomputed from sufficient primary records. If dosing records are absent, report those columns as unreproducible provider estimates, not validated model targets.
7. Audit the PAR limitation: Data.gov states the PAR sensor was connected to only one pond. Do not assign that PAR channel to all ponds as if independently measured.
8. Use site/pond/batch-grouped holdouts. No random-row split.
9. Report biomass reconstruction error, missingness, coverage, uncertainty, site-to-site variance and held-out performance. If parameter identifiability fails, retain descriptive status.

### UFS-1 specific use

Canonical record: [Data.gov UFS-1](https://catalog.data.gov/dataset/unified-field-study-1-ufs-1). The Data.gov catalogue lists 17 resources and describes a six-site operational run-through with common *N. oceanica* KA32 protocol. Its operation CSV explicitly states that no harvests were conducted. Its operation file explicitly states there were no harvests. It can quantify whether sites maintained comparable telemetry/chemistry under the common protocol, but cannot independently support harvest-yield or nutrient-efficiency calibration.

## EDEN ISS 2020 — provider inventory and capability

Canonical record: [Zenodo DOI 10.5281/zenodo.11485183](https://zenodo.org/records/11485183). One ZIP, 36.3 MB; provider MD5 above; CC BY 4.0.

- 97 sensor CSV files, each with 105,119 reported data points.
- Nominal sampling interval: 300 seconds.
- Start/end: 2020-01-01 00:00:05 to 2020-12-30 23:55:00.
- Subsystems: AMS-FEG, AMS-SES, ICS, NDS, TCS.
- Channels include CO2, PAR, RH, temperature, VPD, lamp temperature above growth trays, nutrient solution EC/level/pH/pressure/temperature/volume, and valve states.
- ZIP also includes `edeniss2020.csv` (measurement descriptions/units) and `README.md`.

### EDEN ISS scientific capability gate

**Target capability:** reconstruct time-aligned environmental and nutrient-delivery subsystem states, quantify sensor quality and detect cross-subsystem anomalies. It is not a complete crop mass-balance dataset.

After retrieval:
1. Verify provider MD5 and compute SHA-256; record archive and per-member hashes.
2. Inventory ZIP members before extraction; reject path traversal, symlinks and duplicate normalized paths.
3. Preserve original timestamps and determine timezone/time semantics from README; do not assume UTC without evidence.
4. Validate 97 expected channels and reconcile each channel with the unit dictionary.
5. Test expected 300-second cadence, duplicates, gaps, irregular intervals, flatlines, outliers, sensor resets and channel-specific missingness.
6. Identify physical sensor location and subsystem. The 38 ICS temperature channels are measured above individual growth trays; they are not automatically canopy or root-zone temperatures.
7. Treat redundant CO2/PAR/RH sensors as separate channels until calibration and location prove interchangeability.
8. Reconstruct NDS tank state from level/volume/EC/pH/temperature and valve/pressure channels; do not infer ion-specific uptake from EC or level alone.
9. Use blocked temporal holdouts (e.g., whole weeks/months), never random time rows.
10. Report anomaly detection precision/recall only if independently labelled events exist; otherwise report unsupervised anomaly scores and expert-reviewed examples without claiming accuracy.

## Provider-specific downloader requirements

### OpenEI / NREL
- HTTPS host allow-list: `data.openei.org` only for the exact catalogue-distributed file paths.
- Pin dataset submission IDs (UFS-1 `685`, UFS-2 `689`) and canonical filenames.
- Do not follow arbitrary redirects. If OpenEI changes hosts, fail closed and require a reviewed allow-list update.
- Apply per-file byte limits, total-batch budget, timeouts, streaming SHA-256, atomic rename, no overwrite.
- Capture catalogue metadata snapshot, license URL, retrieval timestamp and exact source URL.
- Parse PDFs only after raw preservation; do not substitute extracted text for source bytes.

### Zenodo
- HTTPS host allow-list: `zenodo.org` for record/API/file endpoints.
- Pin record DOI and version `1.0.0`; verify the API record's file list, size, checksum and license before downloading.
- Require archive size to match the provider record; verify MD5 and compute SHA-256 locally.
- Enforce ZIP member path safety, decompression budget and member count; do not extract blindly.
- Capture record JSON and file metadata separately from raw archive.

## Acceptance status

| Source | Provider metadata | File inventory | Raw bytes | QC | Analysis | Calibration/validation |
|---|---|---|---|---|---|---|
| UFS-2 | inspected | 19 Data.gov entries; 14 downloadable files (17.15 MB) on OpenEI | not retrieved; environment DNS blocker | not run | not run | none |
| UFS-1 | inspected | 17 catalogue resources | not retrieved | not run | not run | none |
| EDEN ISS | inspected | 1 ZIP, 36.3 MB; 97 channels | not retrieved; environment DNS blocker | not run | not run | none |

## Sources inspected

- [UFS-2 Data.gov catalogue](https://catalog.data.gov/dataset/unified-field-study-2-ufs-2)
- [UFS-1 Data.gov catalogue](https://catalog.data.gov/dataset/unified-field-study-1-ufs-1)
- [EDEN ISS Zenodo record](https://zenodo.org/records/11485183)
- UFS-2 source file definitions and descriptions are provided in the Data.gov distribution metadata; the PAR sensor limitation and technical-replicate averaging are explicit provider notes.
\n\n### Additional source-level corrections\n\n- Data.gov's UFS-2 record lists 19 resources, while the OpenEI landing page identifies 14 actual downloadable files totalling 17.15 MB. The difference is catalogue reference links versus downloadable assets; acquisition planning should use the OpenEI file inventory.\n- UFS-2 composition values are averaged over technical replicates; provider notes identify missing values from QC failures or collection errors. The technical-replicate variance is therefore unavailable in the released aggregate table.\n- The complete UFS-2 instrumentation file includes dissolved oxygen, but the PAR sensor was connected to only one pond. Never treat this as per-pond PAR coverage.\n- UFS-1's operation CSV states there were no harvests. This confirms its proper role as a site/protocol/instrumentation comparability baseline rather than a harvest productivity dataset.\n

## CI execution receipt — 2026-12-29

The research retrieval workflow has been separated from the fast architecture/regression workflow. It now runs only when research ingestion code, approved source catalogues/registries, raw research data or its own workflow definition change; documentation and discovery-queue edits do not trigger another long retrieval run. It also supports manual dispatch.

### Retrieval run 52538150995

- BCO-DMO source bytes and the existing SHA-256 retrieval manifest verified.
- CCMP1629 Series 4A exploratory fit reran.
- Zenodo 17041810 metadata request timed out on the first attempt, then succeeded on retry 2; Zenodo 16912088 and Figshare 28801286 metadata succeeded on the first attempt.
- The selected 33 lettuce archive members (README, two workbooks and 30 labelled images) returned **EXISTING_RAW_ARCHIVE_REVERIFIED_NO_CHANGES**. The 743 MB source ZIP was not downloaded again.
- Artifacts uploaded: approved research data 69,145,790 bytes; CCMP1629 analysis 77,273 bytes; lettuce metadata 23,238 bytes.
- No new UFS or EDEN ISS raw files were downloaded in this run.

### Architecture run 52538461664

- Ubuntu Python 3.12: **341 tests passed**.
- Windows Python 3.12: **341 tests passed**.
- JSON schema syntax and planned upstream-record checks passed.
- Wheel and source distribution built; clean virtual-environment wheel installation and smoke test passed.

### Archive idempotency correction

The Zenodo archive fast path now requires:
1. exact requested member names (wildcards cannot falsely claim a complete cached selection);
2. all requested members present and hash-verified in the manifest;
3. current provider archive MD5 equal to the MD5 recorded for every selected member.

If the provider MD5 changes, existing members are re-extracted and their SHA-256/manifest records updated. Two regression tests cover unchanged-MD5 skip and changed-MD5 re-extraction. This prevents repeated 743 MB downloads without allowing stale members to survive a changed source archive.


## ATP3 UFS-2 acquisition and profile receipt — 2026-12-29

**Acquired:** OpenEI submission 689, UFS-2, *Nannochloropsis oceanica* KA32. The GitHub Actions research workflow retrieved all 14 allow-listed files (7 CSVs and 7 definition PDFs), totaling **17,983,321 bytes**, under an 18,000,000-byte batch budget. All 14 local SHA-256 values and byte counts are recorded in data/raw/research/retrieval_manifest.json. OpenEI did not publish per-file provider checksums; local hashes prove byte preservation after retrieval, not independent provider authenticity.

**Profile:** data/processed/research/atp3-ufs2/quality_report.md and quality_report.json. Status is PROFILED_NOT_CALIBRATED.

- Harvest file: 326 rows. All 326 harvest events join to the 326 harvest rows in summary.combined using site, source, batch, normalized pond, calendar date, treatment and harvest number.
- Harvest mass identity passes: AFDW mass = harvest volume × AFDW concentration; maximum residual is 7.39e-13 g.
- The summary file has 2,078 nonblank rows and 19,030 fully blank records; it also contains 12 exact duplicate rows. The instrumentation file has 352 exact duplicate rows.
- Composition: 212/212 rows join by Tracking.ID; 27 summary tracking IDs have no composition record. Site, strain, source and batch agree. Pond identifiers require formatting normalization (1–6 versus P1–P6); the composition ExperimentID APR032104 differs from summary APR032014; 156 analytical sample IDs differ because the composition IDs include replicate suffixes.
- Provider nitrate/phosphorus efficiency ratios are internally reproducible from utilized/supplied values within 0.05 percentage points. This does not independently reconstruct the supplied/utilized masses.
- PAR is missing in 85.09% of instrumentation records. Conductivity ranges to 61,375.81 under the header Cond (mS.cm); retain raw values and resolve the unit scale before conversion. DO ranges from -0.02 to 60.01 mg/L and pH from -0.01 to 14.01, requiring sensor/QC review.
- NH4 concentration and OD680 are 100% missing in the summary table. There is no direct CO2 gas flux or oxygen evolution flux.

**Decision:** UFS-2 is now suitable for an exploratory KA32 open-pond harvest/operations and sensor-QC module. It is not nutrient-balance validated, not a gas-flux dataset and not underwater PBR validation. Next acquisition priority is UFS-3 and UFS-5, then UFS-4 and UFS-6.
