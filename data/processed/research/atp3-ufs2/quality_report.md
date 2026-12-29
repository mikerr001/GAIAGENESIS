# ATP3 UFS-2 Dataset Profile and QC Receipt

- Dataset: ATP3 Unified Field Study 2 (UFS-2)
- Organism: Nannochloropsis oceanica KA32
- Status: **PROFILED_NOT_CALIBRATED**
- Retrieved files: 14 (17,983,321 bytes); all local SHA-256 checks verified.
- Provider per-file checksums: not published in the OpenEI inventory; local SHA-256 values are recorded in the retrieval manifest.

## File profiles

| File | Nonblank rows | Blank rows | Columns | Exact duplicate rows | Duplicate key rows |
|---|---:|---:|---:|---:|---:|
| harvestdata.apr032014.ka32.csv | 326 | 0 | 14 | 0 | 0 |
| summary.combined.apr032014.ka32.csv | 2,078 | 19,030 | 53 | 12 | 3 |
| instrumentation.apr032014.ka32.csv | 145,563 | 0 | 13 | 352 | 352 |
| instrumentation.daily.apr032014.ka32.csv | 1,452 | 0 | 14 | 0 | 0 |
| weather.apr032014.ka32.csv | 24,621 | 0 | 9 | 0 | 0 |
| weather.daily.apr032014.ka32.csv | 236 | 0 | 10 | 0 | 0 |
| atp3ufs2composition.csv | 212 | 0 | 13 | 0 | 0 |

## Reconciliation results

- Harvest dry mass identity: PASS; n=326; maximum absolute residual 7.3896445e-13 g for AFDW mass = harvest volume × AFDW concentration.
- Harvest-to-summary join: PASS; 326/326 harvest rows matched using site/source/batch/pond/date/treatment/harvest.
- Composition-to-summary join: PASS_WITH_SOURCE_IDENTIFIER_FORMAT_WARNINGS; 212/212 composition records matched by Tracking.ID; 27 summary tracking IDs have no composition record.
- Composition ExperimentID values: APR032104; summary ExperimentID values: APR032014. Preserve the discrepancy; do not join on ExperimentID.
- PAR missingness in instrumentation: 85.09% across 145,563 records.
- Conductivity raw range under header Cond (mS.cm): [0.01, 61375.81]; unit-scale review required=True.

## QC findings

- **SUMMARY_CONTAINS_FULLY_BLANK_RECORDS** (DATA_QC): 19030
- **SUMMARY_EXACT_DUPLICATE_ROWS** (DATA_QC): 12
- **INSTRUMENTATION_EXACT_DUPLICATE_ROWS** (DATA_QC): 352
- **COMPOSITION_EXPERIMENT_ID_MISMATCH** (JOIN_REVIEW): see JSON receipt
- **CONDUCTIVITY_UNIT_SCALE_SUSPECT** (UNIT_REVIEW): [0.01, 61375.81]
- **PAR_COVERAGE_LIMITED** (COVERAGE_LIMIT): 85.08549562732287

## Scientific limits

- One strain (KA32) and outdoor pond systems only; not direct underwater PBR or PCC 7942 calibration.
- DO is a concentration/saturation state, not oxygen evolution or gas-transfer flux.
- No direct CO2 gas flux is present in this dataset.
- Provider-supplied/utilized N/P masses are source-reported derived values; the efficiency ratio can be reproduced, but primary dosing and reservoir-volume terms are not independently closed here.
- PAR is pond-limited and largely missing; do not impute it across ponds.
- Conductivity values conflict in scale with the mS/cm header; retain source units until verified.

## Promotion decision

This dataset is suitable for an exploratory open-pond KA32 harvest/operations and sensor-QC module. The harvest mass identity and cross-file joins provide measurable data-integrity checks. It is **not calibrated or validated** for the coupled GAIAGENESIS biosphere, nutrient closure, oxygen evolution, or underwater PBR operation.
