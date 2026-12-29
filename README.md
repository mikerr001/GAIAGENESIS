# GAIAGENESIS

**Evidence-led digital-twin framework for coupled algae–crop resource cycling in harsh environments.**

This is the dedicated GAIAGENESIS monorepo, following Chapter 15: **monorepo as container, not code-level fusion**. Underwater and Kenyan arid/semi-arid enclosure scenarios are co-primary; Mars is a secondary closure-rigor scenario.

## Current implementation

- **IMPLEMENTED / TESTED:** dimensional unit registry, inventory balance, multi-inventory transfer accounting, stoichiometric reaction-extent accounting, fixed-step clock and deterministic multi-rate schedule.
- **IMPLEMENTED / TESTED:** canonical elemental resource state vector for C, N, P, O and H2O, positive source-to-destination flux contract, and per-resource conservation audits.
- **IMPLEMENTED / TESTED:** explicit synthetic algae-to-crop transfer paths for carbon, nitrogen, phosphorus, oxygen and water.
- **IMPLEMENTED / TESTED:** PBR native-state bridge converting biomass quotas and mmol/L concentrations to kg elemental pools, including liquid water and PBR-04 headspace oxygen. PBR-06 habitat inventories also map to canonical pools. These are state snapshots, not inferred fluxes.
- **IMPLEMENTED / TESTED:** scenario/evidence validation, reference-run orchestration, reporting, CLI, synthetic underwater/Kenyan ASAL fixtures.
- **IMPLEMENTED / TESTED:** versioned JSON adapter envelope and fail-closed subprocess runner.
- **IMPLEMENTED / TESTED:** project study workflows can select registered model adapters, preflight their requests, execute through the allow-listed runner, and persist self-contained receipts with exact request/result hashes, pinned source metadata and explicit evidence status. The same study workflow can attach evidence-linked calibration/validation diagnostics, source records, acceptance criteria and reviewer decisions without automatically changing model maturity.
- **IMPLEMENTED / TESTED:** organism/process exchange ledger accepts explicitly declared algae/crop process fluxes, species/taxon identifiers, evidence classes and source references; it reuses the canonical C/N/P/O/H2O conservation audit and persists input/result hashes in project study receipts. It does not infer growth rates, stoichiometry or biological kinetics.
- **IMPLEMENTED / ARCH_EXPLORE:** GAIAGENESIS_THERMAL_RC_V1 single-zone transient thermal screening adapter solves a declared lumped energy balance, reports temperature trajectories and energy residuals, and is selectable through project studies. It is not a validated enclosure or multiphysics solver.
- **IMPLEMENTED / ARCH_EXPLORE:** GAIAGENESIS_ENGINEERING_SCREENING_V1 provides static hydrostatic pressure, Archimedean buoyancy and steady single-pipe Darcy-Weisbach pressure-loss screening with explicit SI inputs. It does not perform structural analysis, network hydraulics or CFD.
- **IMPLEMENTED / TESTED:** sampled organism-process fluxes can be integrated across explicit study windows using zero-order hold, strict time coverage and no extrapolation; raw samples and integrated mass are retained in study receipts.
- **IMPLEMENTED / TESTED:** evidence-linked model evaluation separates CALIBRATION and independent VALIDATION dataset IDs, computes bias/MAE/RMSE/R2 diagnostics and supports user-declared acceptance criteria with an explicit reviewer state. Metrics never automatically promote maturity to CALIBRATED or VALIDATED.
- **IMPLEMENTED / TESTS ADDED — CI PENDING:** Replicad STEP B-rep and derived STL artifacts are persisted content-addressably and attached to immutable project revisions; optional ASCII Gmsh/VTU/Abaqus mesh files are stored with explicit units and coordinate-system metadata after format/connectivity checks.
- **IMPLEMENTED / TESTS ADDED — CI PENDING:** constrained 2-D point/line sketches support fixed, coincident, horizontal/vertical, distance, equal-length and angle constraints through a damped Gauss-Newton solver with residual and degrees-of-freedom reporting.
- **IMPLEMENTED / TESTS ADDED — CI PENDING:** versioned assembly definitions validate rigid-body transforms and preserve mate definitions by design revision; 3-D mate solving remains not implemented.
- **IMPLEMENTED / TESTED:** twelve immutable Git submodules, including the existing PBR Digital Biosphere source, clone at their pinned commits.
- **IMPLEMENTED / TESTED:** SIMOC-ABM adapter executed against the actual pinned upstream runtime.
- **IMPLEMENTED / TESTED:** PBR-02 and PBR-02/PBR-04 reactor adapters executed against pinned source.
- **IMPLEMENTED / TESTED:** PBR-03 Synechococcus circadian phase adapter, PBR-05 read-only supervisory recommendation adapter and PBR-06 habitat inventory adapter.
- **IMPLEMENTED / TESTED:** CNW-Grass ADEL-Wheat/Soissons reference adapter and isolated conda runtime smoke. It is field/soil-based, C/N/water only, not hydroponic, and not calibrated for Kenyan ASAL.
- **IMPLEMENTED / ARCH_EXPLORE:** Energy Cascade AMI subprocess adapter with strict daily-input validation and native-output provenance; canonical resource mapping is explicitly disabled pending equation/unit audit.
- **IMPLEMENTED / ARCH_EXPLORE:** AquaCrop v7.3 workspace-scoped project-package subprocess adapter; native `.OUT` artefacts are hashed and returned without parsing or canonical flux mapping.
- **IMPLEMENTED / ARCH_EXPLORE:** GreenLight Katzin/Vanthoor tomato subprocess adapter with allow-listed profiles, workspace-contained optional weather inputs, per-run output isolation, native CSV schema/unit metadata checks and explicit disabled canonical resource mapping.
- **PENDING:** native crop-output parsers and unit audits, parameterization, calibration and validation; coupling PBR snapshots to independently computed crop/process fluxes; formal SIMOC GPL-3.0 admission; adapters for Tubular PBR, FarmingPy, OpenAlea model packages, Pomona and Agronaut. Crop-model source selection is now scenario-specific: AquaCrop v7.3 for soil-based ASAL field scenarios, Energy Cascade AMI for exploratory controlled-environment lettuce work, and GreenLight for greenhouse climate/energy and tomato crop-growth candidate studies. Neither is yet mapped into canonical resource pools.
- **NOT IMPLEMENTED / NOT VALIDATED:** biological calibration, species-specific validation, crop performance, validated environmental/structural models, field performance or human life-support claims.

**Verification:** commit 35dc254 was verified by the architecture/package workflow: **319 tests passed on Ubuntu/Python 3.12 and 319 passed on Windows/Python 3.12**, including schema validation, wheel/source builds and clean wheel installs. The same workflow retrieved and SHA-256-verified six approved BCO-DMO Series 4A CSV files, derived 64 CCMP1629 tube growth-rate observations, fitted the first empirical response model, and committed the raw data plus analysis outputs. The registered CCMP1629 adapter and its project-runner tests were added afterward and await current-head CI verification.

## Clone and initialize

    git clone --recurse-submodules https://github.com/mikerr001/GAIAGENESIS.git
    cd GAIAGENESIS
    git checkout feature/chapter-15-monorepo-foundation
    git submodule status
    python -m pip install -e ".[dev]"
    python -m pytest

If already cloned without submodules:

    git submodule update --init --recursive

Install optional PBR and SIMOC runtimes:

    python -m pip install -e ".[simoc,pbr]"
    python -m pip install -e tools/simoc-abm

## Launch the Engineering Preview

Install the package, then start the local browser workspace:

On Windows with Python 3.12 installed, run `scripts\\run-preview-windows.bat`. On Linux/macOS with Python 3.12 or 3.13, run `sh scripts/run-preview.sh`. Or install manually:

    python -m pip install -e .
    gaiagenesis serve

Open http://127.0.0.1:8765 in a browser. The current Termux Python 3.14 environment is outside the declared support range; use the Windows launcher or a Python 3.12/3.13 Linux environment. The preview supports underwater, Kenya ASAL and blank project templates; requirement authoring; a versioned component catalogue; typed port connections; a schematic topology view; metre-based rectangular, box and cylindrical envelope geometry; scenario boundary-condition authoring; immutable design revisions; preflight; immutable design-inspection and selected-model run receipts; optional canonical C/N/P/O/H2O inventory-transfer accounting with conservation audits; evidence-tagged biological exchange with sampled flux integration; selected thermal, hydrostatic, buoyancy and pipe-loss screening adapters; project-integrated calibration/validation diagnostics; and geometry and optional resource-pool comparison between runs. Data is stored under data/workspace by default. The server binds to 127.0.0.1 and is not intended to be exposed to a public network.

The included study is a bounded engineering-graph and geometry inspection with optional user-specified canonical resource accounting, evidence-tagged organism/process exchange accounting and registered model execution. The optional Replicad CAD workbench provides an exact-solid preview for box and cylinder primitives plus STEP/STL export after its separate Node build. It persists STEP B-rep and derived STL artifacts against immutable project revisions. The workbench also exposes a limited 2-D constrained sketch solver, versioned assembly definitions and byte-preserving import of Gmsh/VTU/Abaqus solver meshes. Imported meshes are format/connectivity-checked but not quality- or solver-validated; assembly mates are stored but not solved; sketch-to-solid feature generation and downstream FEA/CFD remain future work. This release is not a dynamic biosphere simulator, CFD/FEA solver or validated digital twin. The result's maturity is IMPLEMENTED; it does not imply CALIBRATED or VALIDATED.

Full instructions, API routes, evidence labels and limitations are in the [Engineering Preview User Guide](docs/USER_GUIDE_ENGINEERING_PREVIEW_v0.1.md).

To build the optional CAD workbench, initialise the pinned Replicad submodule and run `scripts\\build-cad.bat` on Windows or `sh scripts/build-cad.sh` on Linux/macOS (Node.js 24.19.0 or newer). Then open http://127.0.0.1:8765/cad/ while the Python preview is running. The Python core and accounting engine do not require Node.js.

## Scenario crop-model smoke checks

The two crop-model sources are isolated from the core Python package:
- AquaCrop v7.3 field/ASAL engine (Fortran): `bash scripts/smoke-aquacrop.sh` (requires GNU Fortran and Make; compiles source and compares the upstream Ottawa reference outputs).
- Energy Cascade AMI lettuce model: install the optional extra with `python -m pip install -e ".[energy-cascade]"`, then run `python scripts/smoke-energy-cascade.py` (synthetic runtime fixture only).

These checks do not calibrate either model for Kenya, underwater agriculture or a particular crop cultivar. Native outputs are not yet mapped into canonical C/N/P/O/H2O pools.

## Greenhouse/tomato model adapter (optional)\n\nGreenLight is pinned at `tools/greenlight`. Install its heavier dependencies in a separate Python 3.12 environment with `python -m pip install -e tools/greenlight`; do not install them into the core environment unless needed. Run `python scripts/smoke-greenlight.py` for the one-day constant-weather software smoke. For a real scenario, place a GreenLight-formatted weather CSV under `data/workspace` and set `weather_file` to its workspace-relative path in the request. The adapter preserves native output metadata and hashes; it does not emit canonical crop/resource fluxes. See [GreenLight adapter documentation](adapters/greenlight/README.md) and [ADR-0011](docs/architecture/ADR-0011-GREENLIGHT-CEA-MODEL.md).\n\n## Run the accounting tools

    gaiagenesis models --scenario-domain controlled_environment
    gaiagenesis run-model ENERGY_CASCADE_AMI_LETTUCE configs/energy_cascade/ami_synthetic_request.json --timeout 300 --output results/energy-cascade.json
    gaiagenesis run-model KATZIN_2021_GREENHOUSE_TOMATO configs/greenlight/constant_weather_smoke_request.json --timeout 300 --output results/greenlight.json
    gaiagenesis validate configs/underwater/reference_scenario.json
    gaiagenesis network configs/network/two_inventory_transfer.example.json
    gaiagenesis reaction configs/reactions/water_formation.example.json
    gaiagenesis couple configs/coupled/algae_crop_synthetic.json
    gaiagenesis run-model GAIAGENESIS_THERMAL_RC_V1 configs/thermal/thermal_rc_synthetic_request.json --output results/thermal-rc.json
    gaiagenesis run-model GAIAGENESIS_ENGINEERING_SCREENING_V1 configs/engineering_screening/underwater_hydrostatic_screen_request.json --output results/hydrostatic.json
    gaiagenesis run-model GAIAGENESIS_ENGINEERING_SCREENING_V1 configs/engineering_screening/underwater_buoyancy_screen_request.json --output results/buoyancy.json
    gaiagenesis evaluate configs/evidence/synthetic_demo_prediction_evidence.json --source-registry configs/evidence/synthetic_demo_source_registry.json --output results/evidence/evaluation.json

## Run isolated model adapters

All adapters consume a versioned JSON request on stdin and return a versioned JSON result on stdout. The `gaiagenesis run-model MODEL_ID REQUEST.json` command resolves only adapter paths admitted by the model registry, applies a bounded subprocess timeout, validates the result envelope, and can save a result receipt. Optional model runtimes must be installed in the active Python environment; GreenLight remains separate from the core install:

The AquaCrop adapter accepts a complete, user-prepared AquaCrop project package located under `data/workspace` (or `GAIAGENESIS_WORKSPACE`). Build the pinned Fortran executable with `make -C tools/aquacrop/src -j2 bin`, or set `GAIAGENESIS_AQUACROP_EXECUTABLE` to a compatible AquaCrop v7.3 executable. For a software smoke only, copy the upstream Ottawa testcase to `data/workspace/aquacrop_projects/ottawa_reference`; that dataset is not Kenyan calibration evidence.

    python adapters/pbr02/runner.py < configs/pbrbiosphere/pbr02_request.json > results/pbr02.json
    python adapters/pbr02-pbr04/runner.py < configs/pbrbiosphere/pbr02_pbr04_request.json > results/pbr02-pbr04.json
    python adapters/pbr03/runner.py < configs/pbrbiosphere/pbr03_request.json > results/pbr03.json
    python adapters/pbr05/runner.py < configs/pbrbiosphere/pbr05_request.json > results/pbr05.json
    python adapters/pbr06/runner.py < configs/pbrbiosphere/pbr06_request.json > results/pbr06.json
    python adapters/cnwgrass/runner.py < configs/cnwgrass/wheat_vegetative_reference_request.json > results/cnwgrass-wheat.json
    python adapters/energy_cascade/runner.py < configs/energy_cascade/ami_synthetic_request.json > results/energy-cascade-ami.json
    python adapters/aquacrop/runner.py < configs/aquacrop/project_package_request.json > results/aquacrop.json\n    python adapters/greenlight/runner.py < configs/greenlight/constant_weather_smoke_request.json > results/greenlight.json

CNW-Grass currently exposes only the pinned ADEL-Wheat/Soissons reference profile and requires its separate OpenAlea conda environment. It is not a Kenyan ASAL result or underwater crop model. PBR-03 is restricted to Synechococcus elongatus PCC 7942. PBR-05 produces recommendations only and cannot issue actuator commands. PBR-06 is a constant-flux habitat inventory ledger, not a safety model. PBR-02/PBR-04 CO2 gas transfer is deliberately disabled pending suitable carbonate speciation.

## Project simulation workflows

The Engineering Preview study tab can select one or more registered model adapters, submit model-specific parameter JSON, preflight selections and save model request/result hashes and pinned source provenance in project run receipts. The current layer preserves each model's native output; it does not automatically synchronize model clocks or infer canonical algae-crop resource fluxes. See [the project simulation execution contract](docs/architecture/PROJECT_SIMULATION_EXECUTION_CONTRACT_v0.1.md).

## Architecture and ownership

GAIAGENESIS owns canonical shared state, simulation clock, flux sign conventions, coupling, orchestration, evidence governance and reporting. External models remain independent source projects under tools/; adapters under adapters/ translate their native APIs into the versioned JSON runner contract. Adapters may not redefine or silently mutate canonical shared state.

**CAD kernel:** [Replicad](https://github.com/sgenoud/replicad) v1.2.2 is pinned at `tools/replicad` (MIT; its OpenCascade WebAssembly dependency is LGPL-2.1-only). The optional browser workbench builds exact box/cylinder solids in a worker, renders them, exports STEP/STL and persists those files against immutable project revisions. It also exposes the limited 2-D sketch solver, assembly definitions and solver-mesh file exchange with ASCII format/connectivity checks. It does not yet solve 3-D assembly mates, generate solver meshes or run FEA/CFD. See [ADR-0009](docs/architecture/ADR-0009-REPLICAD-CAD-KERNEL.md), [the v0.1 integration contract](docs/integrations/REPLICAD_KERNEL_INTEGRATION_v0.1.md) and [the v0.2 CAD geometry contract](docs/architecture/CAD_GEOMETRY_INTEGRATION_CONTRACT_v0.2.md).

**Scenario-specific crop models:** [AquaCrop v7.3](https://github.com/KUL-RSDA/AquaCrop) is pinned for soil-based field/ASAL scenarios (BSD-3-Clause), and [Energy Cascade Models](https://github.com/donaldscoon/Energy_Cascade_Models) is pinned as an exploratory controlled-environment lettuce model (MIT). Their adapters, unit audits and scientific validation are still in progress. See [ADR-0010](docs/architecture/ADR-0010-SCENARIO-CROP-MODELS.md) and [the crop model integration contract](docs/integrations/CROP_MODEL_SCENARIO_BOUNDARY_v0.1.md).

**Expanded architecture documentation:** start at [docs/architecture/README.md](docs/architecture/README.md). The [Master Product & System Architecture v0.3](docs/architecture/MASTER_PRODUCT_SYSTEM_ARCHITECTURE_v0.3.md) defines the project-centric product, Engineering Design and Biosphere Simulation environments, workflows, data/evidence contracts, model integration, UI behaviour, run lifecycle, acceptance criteria and staged roadmap. The [Implementation Blueprint v0.1](docs/architecture/IMPLEMENTATION_BLUEPRINT_v0.1.md) translates that architecture into proposed package boundaries, application services, persistence behaviour, user stories and build order. The [Architecture Decision Register v0.1](docs/architecture/DECISION_REGISTER_v0.1.md) records proposed choices, alternatives and unresolved decisions; none are marked accepted. These are proposed supplements and do not silently supersede the existing scientific Master Specification.

See the Chapter 15 policy, coupling contract, PBR engine migration note, v0.4.0 migration receipt, upstream integration plan and pinned upstream register.

## Scientific and licensing boundaries

A Git submodule is a pinned source link, not proof of scientific applicability. A runtime smoke verifies execution and the adapter boundary only. Generic elemental transfer accounting is not biological kinetics. Software tests do not establish crop yield, nutrient uptake, gas exchange, reactor safety, underwater suitability or field validation.

The PBR source repository has no LICENSE file at the pinned revision; treat it as internal source. SIMOC GPL-3.0 redistribution admission remains pending. Tubular PBR is not integrated because its pinned Julia script lacks a callable parameterized API. FarmingPy, OpenAlea.Core, Pomona and Agronaut have distinct data/framework/sensor/calculator roles and require specific adapter scopes. MAGMA is blocked by its checked-in licence terms; SERENITY remains on hold; BioSim is reference-only.


## Biological exchange, thermal screening and evidence evaluation

The project Study tab accepts an optional organism/process exchange JSON. Start from [the synthetic example](configs/coupled/biological_exchange_synthetic.json), then replace its pools, taxa, process records, rates and evidence provenance with project-specific data. The example is explicitly synthetic and is not a biological rate set. Measured or literature-supported processes must reference a matching source record; the source registry may be included in the exchange JSON.

The registry includes GAIAGENESIS_THERMAL_RC_V1, a single-zone lumped thermal RC screening model. It requires explicit thermal capacitance, envelope UA, ambient temperature and heat loads. Run its synthetic smoke request with the command above. Do not interpret it as a multi-zone greenhouse, radiation, moisture, airflow, structural, CFD or FEA solver.

The evidence evaluation CLI computes prediction diagnostics from a registered dataset. It requires model ID/revision, dataset role, source ID, calibration dataset IDs and observed/predicted records. A VALIDATION dataset ID must differ from all declared calibration IDs. The optional acceptance gate checks user-defined thresholds and records reviewer state; it does not assign CALIBRATED or VALIDATED maturity. See [the biological coupling, multiphysics and validation contract](docs/architecture/BIOLOGICAL_COUPLING_MULTIPHYSICS_VALIDATION_CONTRACT_v0.1.md).


## Structural engineering and biological calibration

The structural solver selection assessment chooses CalculiX as the first optional external FEA candidate because it accepts Abaqus-format input and supports Windows/Linux execution. The adapter and analytical benchmark are not yet implemented. See [the solver selection record](docs/research/STRUCTURAL_SOLVER_SELECTION_v0.1.md).

The research dataset catalogue identifies candidate cyanobacteria and hydroponic lettuce datasets. They are candidates only, not yet ingested or accepted as calibration evidence. In particular, Synechococcus CCMP1629 data must not be treated as PCC 7942 data. See [the dataset admission plan](docs/research/EXPERIMENTAL_DATASET_ADMISSION_v0.1.md) and [the machine-readable candidate list](data/research_dataset_candidates.json).

The optional bounded least-squares utility in gaiagenesis.verification.parameter_fit provides damped Gauss-Newton fitting with box bounds and a local Jacobian-rank diagnostic. It requires a caller-supplied prediction function and scientifically justified data splits and bounds. It does not provide uncertainty intervals, prove practical identifiability, or promote maturity labels.

## Research data and first empirical model

Six CC BY 4.0 BCO-DMO Series 4A datasets for *Synechococcus elongatus* CCMP1629 are now versioned under `data/raw/research/`, with source DOIs, retrieval metadata and SHA-256 checksums. Their combined 14,670 records cover cell abundance/size, POC/PON/chlorophyll, nutrients, dissolved inorganic carbon, pH and raw fluorescence.

The first analysis derives 64 tube-level apparent growth rates from daily cell-concentration measurements and fits an additive categorical treatment-response model. The deterministic within-experiment tube holdout has MAE 0.1952 day-1, RMSE 0.2322 day-1 and R-squared 0.1253. This is a first exploratory response surface, not independent experiment validation or a mechanistic model. The model is registered as `CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1`; it is explicitly scoped to CCMP1629 and cannot supply PCC 7942 parameters or canonical oxygen/crop nutrient fluxes.

Run the reproducible analysis with:

```bash
gaiagenesis datasets verify
gaiagenesis datasets analyze-series4a
gaiagenesis run-model CCMP1629_SERIES4A_ADDITIVE_GROWTH_RESPONSE_V1 configs/research/ccmp1629_series4a_model_request.json
```

See [the first-fit report](docs/research/CCMP1629_SERIES4A_FIRST_FIT_v0.1.md) and [the dataset ingestion protocol](docs/research/DATASET_INGESTION_AND_ADMISSION_v0.1.md).

## Cloud development

GAIAGENESIS includes a private GitHub Codespaces development container (Python 3.12 and Node.js 24) and a Codespaces launcher. See [Cloud workspace setup](docs/CLOUD_WORKSPACES.md). The core application runs through a private forwarded port; do not expose the unauthenticated preview server publicly. Upstream scientific engines remain isolated and may require additional runtimes or larger compute profiles.
