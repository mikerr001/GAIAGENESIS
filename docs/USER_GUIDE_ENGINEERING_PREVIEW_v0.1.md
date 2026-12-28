# GAIAGENESIS Engineering Preview — User Guide v0.1

**Status:** User guide for the executable engineering preview.  
**Capability class:** IMPLEMENTED / TESTED software workflow. The included geometry analysis is not CALIBRATED or VALIDATED.

## 1. What this preview is

The preview is a local-first browser application for authoring an enclosed-agriculture engineering project. It lets a user create a project, record requirements and environment conditions, assemble a typed component graph, define simple component envelopes, preserve design revisions, run a deterministic geometry/graph inspection, optionally execute the existing canonical elemental inventory-transfer ledger using user-specified constant fluxes, and compare run receipts.

The product has two planned connected environments:
- **Engineering Design:** physical system definition, component graph, geometry and requirements.
- **Biosphere Simulation:** resource/process models, biological dynamics, environmental coupling and time-dependent studies.

This preview implements a limited first portion of Engineering Design plus deterministic geometry/graph inspection and an optional canonical resource-accounting execution. It now includes explicit organism/process exchange accounting, a single-zone thermal screening model and evidence-linked prediction diagnostics. It does not yet implement calibrated dynamic biological or environmental models and is not the full Biosphere Simulation environment.

## 2. Supported runtime

- Python 3.12 or 3.13.
- Windows 10/11, Linux or macOS with a supported Python.
- Browser with standard HTML, CSS and JavaScript support.
- Default server bind: `127.0.0.1:8765`.

Python 3.14 is outside the declared project range (`>=3.12,<3.14`). The current Termux Python 3.14 environment cannot install this package without a supported interpreter. Use the Windows launcher or a Python 3.12/3.13 Linux environment.

## 3. Launch

### Windows

From the repository root, run:

```bat
scripts\run-preview-windows.bat
```

The script creates `.venv`, installs the package and starts the server.

### Linux/macOS

```sh
sh scripts/run-preview.sh
```

### Manual

```sh
python -m pip install -e .
gaiagenesis serve
```

Open:

```
http://127.0.0.1:8765
```

Stop the server with Ctrl+C. The default project store is `data/workspace/projects/`; run receipts are stored in `data/workspace/<project-id>/runs/`. These are local generated data and are excluded from Git.

Do not bind this development server to a public interface. It has no user authentication or multi-user access control.

## 4. Create a project

Choose one of three starting points:

| Template | Intended use | Initial contents |
|---|---|---|
| Underwater agriculture | Enclosed underwater cultivation concepts | Enclosure, crop unit, algal unit, reservoir and pump |
| Kenya ASAL enclosure | Arid/semi-arid enclosed agriculture | Same generic starting component set, plus heat/dust/solar/water constraints |
| Blank enclosed system | User-defined system class | Empty design and an initial scenario |

Use a lowercase project ID (for example, `underwater-lab`). Project IDs are stable directory identifiers and cannot contain path separators.

The templates are starting structures, not feasibility assessments. They deliberately do not invent depth, irradiance, ambient temperature, pressure, water chemistry or measured site conditions.

## 5. Define requirements and scenario conditions

On the Overview tab:
- Add requirement statements.
- Assign a category and priority.
- Requirements begin as proposed and are not automatically verified.

On the Study tab:
- Select the project scenario.
- Edit boundary conditions as JSON.
- Record units and evidence classes alongside numeric values.
- Record the time basis.
- Save the scenario before running preflight.

Example boundary-condition object:

```json
{
  "ambient_temperature": {
    "value": 38,
    "unit": "degC",
    "evidence_class": "ASSUMED"
  },
  "solar_irradiance": {
    "value": 650,
    "unit": "W/m2",
    "evidence_class": "ASSUMED"
  }
}
```

The values above are illustrative assumptions only, not measured Kenyan site data. Do not promote assumed values to measured or literature-supported evidence without a traceable source.

## 6. Build the engineering graph

On the Design tab, add components from the current starter catalogue:
- enclosure;
- crop unit;
- algal unit;
- reservoir;
- pump;
- gas exchange;
- energy source;
- sensor and controller.

Each component has a versioned definition, typed ports and a geometry record. The port contract includes direction, domain and medium. A connection is accepted only when source/target directions and domain/medium are compatible.

The topology view is a schematic graph. It is not a scale drawing, piping-and-instrumentation diagram or routing solver.

### Geometry

The current geometry service supports:
- rectangular prism;
- box;
- right circular cylinder.

Dimensions are metres and must be finite and positive. The report calculates:
- component envelope volume (m³);
- component envelope surface area (m²);
- sum of component envelope volumes and surface areas.

These values are geometric envelope quantities only. They do not calculate internal usable volume, wall thickness, mass, packing, headspace, structural strength, pressure loading, heat transfer or manufacturability.

### Optional exact-solid CAD workbench

A separate Replicad/OpenCascade browser workbench is available at `/cad/` after its optional Node build. From the repository root, initialise the pinned submodule and run:
- Windows: `scripts\\build-cad.bat`
- Linux/macOS: `sh scripts/build-cad.sh`

The build requires Node.js 24.19.0 or newer. The workbench creates exact box and cylinder solids in a worker, renders them in a Three.js viewport, exports STEP and binary STL, and persists STEP B-rep plus derived STL artifacts against immutable project revisions. Choose a project and component, then use **Persist STEP B-rep + STL**. An optional ASCII Gmsh 2.x (.msh), VTK XML UnstructuredGrid (.vtu) or Abaqus (.inp) mesh can be imported with declared units and coordinate system. The exchange service checks supported file structure, node/element counts and connectivity references, then records parsed counts, element types and coordinate bounds in the artifact manifest. Unsupported binary/appended encodings are rejected. A passing check is labelled FORMAT_AND_CONNECTIVITY_CHECKED; it is not an element-quality, boundary-condition, STEP-consistency or solver-suitability validation. The application does not generate meshes.

The constrained sketch panel accepts a JSON sketch in metres, containing points, optional line segments and constraints. It supports fixed, coincident, horizontal, vertical, distance, horizontal-distance, vertical-distance, equal-length and angle constraints. **Solve sketch** reports residuals, estimated degrees of freedom and SOLVED / UNDER_CONSTRAINED / OVER_CONSTRAINED_OR_UNSOLVED. **Save sketch** stores the definition and solver receipt on the selected component in a new design revision. This is a limited 2-D numerical point/line solver; it does not yet create OpenCascade faces, wires or extrusions.

The assembly panel is pre-populated with identity placements for the current project components. It accepts validated 4x4 rigid-body transforms and mate definitions. **Validate and save assembly definition** stores the definition under the current immutable design revision. Mate constraints are retained but the 3-D assembly solver is not implemented; there is no motion, interference, contact or structural analysis.

## 7. Design revisions

Use **Create revision snapshot** to make an explicit design variant. In addition, component additions after the initial empty revision, each typed connection, and each geometry update automatically fork a new revision before the edit. This keeps prior design snapshots unchanged, although it can create several small revisions during a sequence of edits. The new revision copies the current component and connection graph, records its parent revision and becomes the current design.

A run stores the complete design-revision snapshot, scenario snapshot and optional resource-accounting input, as well as canonical SHA-256 hashes. Later edits do not rewrite the stored run receipt.

## 8. Run a study

On the Study tab:

1. Select the scenario.
2. Save the scenario if boundary conditions have changed.
3. Run preflight.
4. Resolve any blocking project or geometry errors.
5. Execute the design inspection.

The study checks project integrity and computes geometry. In addition, the Study tab lists registered models with executable adapters. Select one or more models and provide a JSON object keyed by model ID; each value may contain params, context and timeout_seconds. Use the matching adapter request fixture under configs/ as the reference for the model-specific params and context. Run preflight to reject unknown models, analytical-only registry entries, invalid parameter object shapes and invalid timeouts before execution.

Selected adapters run sequentially through the allow-listed JSON subprocess runner. The Runs tab displays each model's status, maturity, execution profile and request/result hashes; expand the full receipt to inspect native outputs, exact inputs, pinned source metadata and errors. A failed adapter is recorded as failed; it is not converted into a successful empty result. Some models require optional dependencies or separate upstream runtimes and will fail clearly if those runtimes are not available in the active Python environment.

This layer preserves native model outputs. It does not synchronize different model clocks, infer C/N/P/O/H2O fluxes, or automatically couple crop and algae outputs. Model run evidence remains NOT_ASSESSED unless a separate calibration/validation process is attached. See the [Project Simulation Execution Contract](architecture/PROJECT_SIMULATION_EXECUTION_CONTRACT_v0.1.md).

### Explicit algae/crop organism-process exchange

The Study tab has an optional organism/process exchange JSON field. Start with configs/coupled/biological_exchange_synthetic.json. Each process must identify its organism ID, taxon, process type and evidence class, and provide explicit fluxes with source/destination pools, resource identity, rate and unit. A measured or literature-supported process must include a source ID and a source registry (the source registry may be embedded in the input).

The exchange ledger uses the same canonical C/N/P/O/H2O state vector and conservation audit. The input and result are stored in the project run receipt with SHA-256 hashes. It does not infer photosynthesis, growth, nutrient uptake, gas exchange, respiration, crop demand, elemental quotas or biological stoichiometry. The synthetic example is not a rate recommendation. A conservation pass means the declared bookkeeping closes; it is not evidence that the process is biologically feasible.
A flux may be a constant rate or a sampled rate series. For a sampled series, timestamps are in seconds from the start of the study, use zero-order hold from one sample to the next, and must cover the entire study window exactly. Extrapolation and mixed rate units are rejected. The receipt retains the raw samples and integrated mass. This is time aggregation, not a coupled biological ODE solver.

### Thermal screening model

GAIAGENESIS_THERMAL_RC_V1 is available in the registered model list. It solves a single-zone lumped thermal RC balance using user-supplied thermal capacitance, envelope UA, ambient temperature and internal/HVAC heat loads. Use configs/thermal/thermal_rc_synthetic_request.json as a software example. Select the model in the Study tab and provide the request config under its model ID in the model-parameters JSON.

This is ARCH_EXPLORE only. It does not model solar radiation, moisture, evapotranspiration, crop canopy, multi-zone airflow, structural loads, pressure, CFD or FEA. The synthetic request is not a site-specific Kenya or underwater design case.

### Hydrostatic, buoyancy and pipe-loss screening

The registered GAIAGENESIS_ENGINEERING_SCREENING_V1 adapter provides static hydrostatic pressure, Archimedean buoyancy and steady single-pipe Darcy-Weisbach pressure-loss calculations. Example requests are in configs/engineering_screening/. These are first-principles screening calculations only. They do not assess pressure-vessel collapse, buckling, tether/anchor strength, stability moments, pump curves, pipe networks, water hammer, cavitation, structural response or CFD. All parameters must be supplied in SI units and interpreted within the stated limitations.

### Calibration and validation diagnostics

The CLI command evaluates measured/predicted pairs against a registered dataset source. A synthetic demonstration is available:

```sh
gaiagenesis evaluate configs/evidence/synthetic_demo_prediction_evidence.json --source-registry configs/evidence/synthetic_demo_source_registry.json --output results/evidence/demo.json
```

The demonstration dataset is synthetic and must not be used as real evidence. For real data, provide a dataset source record, exact model revision, dataset ID, dataset role, variable units, observation times and paired observed/predicted values. VALIDATION records must identify calibration dataset IDs that do not include the validation dataset ID. The evaluation computes bias, MAE, RMSE, normalized RMSE and R-squared where defined.

An optional criteria file can be passed with `--criteria`; reviewer state is set with `--reviewer-decision PENDING|APPROVED|REJECTED`. A threshold pass does not change model maturity. Independent review and release authority remain required before any VALIDATED claim.
The Study tab also accepts the same prediction-evidence JSON and optional criteria JSON directly. Include the source_registry object inside the evidence JSON, then execute the study to store the evidence input, source record, metrics, criteria and reviewer decision in the project run receipt. The Run history shows the evaluation summary and whether the gate is pending, passed or failed.

It can also apply an optional resource-accounting model containing a canonical state vector and user-specified fluxes. The accounting engine supports C, N, P, O and H2O elemental pools and audits conservation; it applies the supplied constant rates and does not infer biological rates. The packaged default UI example covers synthetic C, N, P, O and H2O pools and transfers. It produces an immutable JSON receipt with:
- run ID and timestamp;
- project, revision and scenario IDs;
- pinned input hashes;
- software version;
- preflight diagnostics;
- geometry report;
- optional resource-accounting result and input hash;
- each registered model's exact request, native result, request/result hashes, source revision, maturity and execution status;
- explicit limitations;
- receipt SHA-256.

The receipt may include a native model execution, canonical resource-accounting ledger, explicit organism/process exchange accounting, or a thermal screening result. These capabilities retain separate maturity, execution profile and evidence status; none is automatically calibrated or validated.

## 9. Compare runs

The Runs tab lists stored receipts. When at least two runs exist, select a pair to compare total component envelope volumes. If both runs include resource-accounting results, the comparison also reports per-pool final-mass differences and aggregate resource-total differences. This is a comparison of the supplied accounting inputs and outputs, not biological performance or an optimisation result.

## 10. Import and export

- Use **Export project JSON** to download the project manifest.
- Use **Import project JSON** to import a valid project package.
- Import validates the schema and reference integrity before saving.
- Run receipts are stored separately and are not embedded in the exported project manifest in this release.

Keep independent backups of project JSON and the local run directory when preserving a complete study record.

## 11. API surface

The local application exposes the following JSON routes for its own UI and local automation:

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/projects` | List projects and component categories |
| POST | `/api/projects` | Create a project from a starter template |
| GET | `/api/projects/{id}` | Read a project manifest |
| GET | `/api/projects/{id}/export` | Export project JSON |
| POST | `/api/import` | Import a project manifest |
| POST | `/api/projects/{id}/requirements` | Add a requirement |
| POST | `/api/projects/{id}/components` | Add a component |
| PUT | `/api/projects/{id}/components/{component}/geometry` | Update component geometry |
| POST | `/api/projects/{id}/connections` | Add a typed connection |
| POST | `/api/projects/{id}/revisions` | Create a design revision |
| PUT | `/api/projects/{id}/scenarios/{scenario}` | Update boundary conditions |
| GET | `/api/projects/{id}/preflight` | Run geometry/project preflight |
| POST | `/api/projects/{id}/preflight` | Preflight selected registered models |
| POST | `/api/sketch/solve` | Solve a 2-D constrained sketch |
| POST | `/api/projects/{id}/components/{component}/sketches` | Store sketch and solve receipt in a new revision |
| POST | `/api/projects/{id}/assemblies` | Validate and store an assembly definition |
| GET | `/api/projects/{id}/assemblies` | List revision-keyed assembly definitions |
| POST | `/api/projects/{id}/cad-artifacts` | Persist STEP/STL and optional solver mesh artifacts |
| GET | `/api/projects/{id}/cad-artifacts/{artifact_id}/{filename}` | Retrieve an allow-listed CAD artifact |
| GET | `/api/projects/{id}/geometry` | Calculate geometry report |
| POST | `/api/projects/{id}/runs` | Execute geometry/accounting and selected registered models |
| GET | `/api/projects/{id}/runs` | List run receipts |
| GET | `/api/projects/{id}/compare?left={run}&right={run}` | Compare two geometry receipts |

The server is a local development service. The API is not a hardened multi-user production interface.

## 12. Known limitations

Not implemented in this preview:
- full feature-history parametric CAD, sketch-to-solid feature generation and general-purpose surface/solid modelling beyond box/cylinder recipes;
- 3-D assembly mate solving, kinematics, interference/contact analysis and tolerance stack-up;
- solver mesh generation, mesh topology/quality validation, STEP-to-mesh consistency checking, CFD, FEA, structural, hydrostatic or thermal solvers;
- hydraulic network pressure/flow solving from the design graph;
- dynamic biological growth, crop physiology, algal kinetics or gas-transfer models;
- fully coupled time-dependent algae–crop nutrient, carbon, oxygen and water dynamics;
- calibration, uncertainty quantification for this design inspection, or independent validation;
- model plug-in sandboxing, arbitrary user code execution or multi-user collaboration;
- role-based access, authentication or public deployment hardening.

The existing GAIAGENESIS accounting engines and upstream model adapters remain separate capabilities. Registered adapters can now be selected and executed from project studies, but native outputs are not yet mapped into canonical resource fluxes and no automatic cross-model coupling is performed. AquaCrop v7.3 remains a soil-based field/ASAL model; Energy Cascade AMI is exploratory controlled-environment lettuce work; GreenLight is a tomato greenhouse model; CNW-Grass is a field/soil wheat reference. Their software execution does not establish underwater, hydroponic, Kenyan ASAL or biological validity.

## 13. Evidence and capability vocabulary

- **IMPLEMENTED:** code path exists.
- **TESTED:** specified software tests pass.
- **CALIBRATED:** model parameters have been fitted against appropriate observations with a documented method.
- **VALIDATED:** model performance has been independently assessed against suitable evidence for the stated application.

A passing software test is not biological calibration or engineering validation. Keep synthetic, assumed, measured, literature-supported and unknown inputs distinguishable.
