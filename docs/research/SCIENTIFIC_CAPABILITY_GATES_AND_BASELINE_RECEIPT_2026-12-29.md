# Scientific Capability Gates and Baseline Receipt
**Date:** 2026-12-29  
**Repository:** `mikerr001/GAIAGENESIS`  
**Branch:** `feature/chapter-15-monorepo-foundation`  
**Baseline commit:** `a3392667c3d8bfe3cd547ed6c40b7c4cdc6420b4`  
**Workflow run:** [52415944509](https://github.com/mikerr001/GAIAGENESIS/actions/runs/52415944509)

## 1. Governing rule

GAIAGENESIS will not optimize for the number of connected repositories, adapters, submodules, datasets or passing integration jobs. An integration is justified only when it creates a measurable, reproducible scientific capability that the project did not previously possess.

Every integration dossier must answer:

1. **What scientific question becomes answerable?**
2. **Which new observables or independently constrained parameters does it contribute?**
3. **What are the units, experimental units, time base, spatial scale, organism/strain/cultivar and operating regime?**
4. **What is measured directly, derived by a justified equation, borrowed as a literature prior, process analogue, synthetic-only, or unavailable?**
5. **What data-quality, missingness, replicate, provenance and uncertainty checks were run?**
6. **What is the measurable improvement over the pre-integration baseline?** Report coverage, identifiability, uncertainty reduction, prediction error, residual structure or decision sensitivity—not just a successful import.
7. **What independent evidence supports the result?** Group repeated measurements by biological experimental unit, reactor, batch, campaign or site. Random row splits are not acceptable.
8. **Which outputs may enter the shared resource ledger?** Default is none until a mapping dossier is reviewed and approved.

A clone, API adapter, downloaded file, dashboard, model launch, passing unit test or green CI badge is infrastructure evidence. It is not biological validation.

## 2. Mandatory evidence labels

Apply the repository's evidence-state vocabulary without promotion by implication:

- `IMPLEMENTED`: executable code or documented method exists.
- `TESTED`: software behavior is covered by reproducible tests.
- `CALIBRATED`: parameters estimated against suitable measurements within a stated scope.
- `VALIDATED`: frozen model evaluated against genuinely independent evidence.

Dataset stages remain separate: `DISCOVERED` → `RETRIEVED` → `PROFILED/QC` → `ADMITTED_FOR_ANALYSIS` → `CALIBRATED` → `INDEPENDENTLY_VALIDATED`. A source may be rejected or held at any stage.

## 3. DATA-020: BCO-DMO baseline receipt

The existing GitHub Actions workflow ran on commit `a3392667c3d8bfe3cd547ed6c40b7c4cdc6420b4`.

- Research-data retrieval job: successful.
- Six BCO-DMO Series 4A source files: manifest byte counts and SHA-256 verification returned `ALL_RAW_FILES_VERIFIED`.
- Analysis output: 14,670 rows across the six source tables; 64 tube growth-rate trajectories; 256 LC3 curves; 1,792 LC3 phase records; 672 treatment/light response groups.
- Regression suite: **324 passed in 5.78 s** on Ubuntu / Python 3.12.
- Windows / Python 3.12 regression, schema, build and clean-wheel smoke-test job: successful.
- The workflow completed successfully. This is evidence of reproducible software execution and source-file integrity, not biological model validation.

### Critical predictive-performance result

The fitted CCMP1629 empirical growth response returned:

| Metric | Holdout result |
|---|---:|
| Independent holdout observations | 24 |
| RMSE | 0.2321798248 day⁻¹ |
| MAE | 0.1952250321 day⁻¹ |
| Bias | 0.0208126354 day⁻¹ |
| R² | 0.1253355268 |

**Decision:** retain as `IMPLEMENTED` and `TESTED`; classify the empirical response as exploratory and **not calibrated / not validated** for predictive use. The low holdout R² means the current model explains little holdout variation. Do not conceal this result or use the fit as a design-grade growth predictor. Next work must inspect residuals by temperature, CO2 and irradiance regime; verify the experimental-unit split; compare a simple baseline; test parameter identifiability and uncertainty; and only then decide whether a revised model is defensible.

The LC3 pipeline correctly labels quantum yield as photophysiology, not direct O2 evolution or carbon fixation. Do not infer absolute photosynthetic rate without absorptance and instrument calibration evidence. Do not transfer CCMP1629 parameters to PCC 7942.

## 4. Scientific capability acceptance gates by workstream

| Workstream | Required measurable contribution | Explicit stop condition |
|---|---|---|
| DATA-021 PNNL PB-DP5 | Reproduce PCC 7942 extracellular sucrose time series; quantify replicate/time coverage, missingness, concentration units, temporal amplitude/phase and uncertainty; grouped holdout if fitting | Sucrose alone cannot establish net carbon fixation, O2 evolution or gas transfer |
| DATA-022 MassIVE | Actual file inventory, checksums and raw-to-processed reconciliation with PNNL package | Partial-public/no file access = blocked receipt, not successful integration |
| DATA-023 GEO GSE288532 | Sample/timepoint/replicate map, gene-ID reconciliation and predeclared circadian hypothesis with multiple-testing control | RNA abundance is not metabolic flux, enzyme activity or direct kinetic rate |
| DATA-024 Mendeley PBR v3 | Process-variable coverage, time-series completeness, unit/lineage audit and grouped-holdout sensor QA benchmark | Different organism/reactor: process analogue only, not target-strain calibration |
| DATA-025 Mendeley h5cp7s67h2 | Correct metadata-only exclusion, recheck availability periodically | No files means no importer, fitting or calibration |
| DATA-026 Zenodo lettuce | Plant-level biomass trajectories and image/plant/time joins; missingness and plant-grouped holdout | Single cultivation cycle; fresh mass is not dry mass |
| DATA-027 USDA Bibb | Formula-preserving workbook ingestion, biological-unit replicate audit and N/P/K response with grouped holdout | Technical/pseudo-replicates cannot be counted as independent biological replicates |
| DATA-027 independent Bibb candidate | Prove campaign/batch independence, then evaluate a frozen model externally | If not independent, it is not validation |
| DATA-028 evidence matrix | Quantified direct/derived/prior/analogue/synthetic/unavailable coverage for canonical state and flux vector | No unsupported concentration-to-flux promotion |
| DATA-029 provider contracts | Contract tests for redirects, limits, checksums, version, licence, duplicates and no-overwrite; quantify failure modes caught | Generic provider abstraction must not weaken provider-specific security boundaries |
| DATA-030 Kenya ASAL forcing | Versioned spatial forcing, temporal completeness, resolution and cross-source disagreement; quantify effect on thermal/water/energy design envelope | Environmental data do not calibrate biological kinetics |

## 5. Integration scorecard required for every agent handoff

Every agent must submit a compact evidence receipt with:

- source identity, version, licence and immutable file hashes;
- exact commit and reproducible command/environment;
- new variables and canonical state/flux elements covered;
- unit/time/space/organism/strain/cultivar mapping;
- independent experimental-unit and replicate structure;
- QC outcomes, exclusions, missingness and provenance;
- equations and assumptions for every derived variable;
- model baseline vs post-integration metric, uncertainty and residual diagnostics;
- holdout partition key and evidence of independence;
- evidence status and allowed downstream use;
- a clear `PASS`, `HOLD` or `REJECT` decision.

No agent may mark an item complete solely because the upstream repository cloned, an adapter returned JSON, a workflow ran, or a plot rendered.

## 6. Cross-system coupling gate

An upstream tool may influence the shared biosphere ledger only after the adapter proves:

1. unit and sign conventions map correctly;
2. the time base and timestep/aggregation semantics are compatible;
3. inputs and outputs have traceable provenance and uncertainty;
4. mass/element balances close within a predeclared tolerance for the relevant boundary;
5. missing or unsupported outputs fail closed rather than silently becoming zero or estimated values;
6. the integration improves a declared design or scientific decision compared with the uncoupled baseline.

Until then, keep the tool as a standalone reference, process analogue or exploratory scenario component.

## 7. Supervisor decision

DATA-020 is complete for source integrity and software regression. It is **not** complete for predictive calibration: the holdout result is weak. DATA-021 and DATA-023 are the next high-value strain-matched evidence streams, but each must pass the capability gates above before its outputs are used. DATA-025 remains intentionally excluded while files are unavailable.

**Programme success metric:** reduction in uncertainty and increase in independently supported coverage of the coupled algae–crop mass, energy, water and control model—not integration count.
