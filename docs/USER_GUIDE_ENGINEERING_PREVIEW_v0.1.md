# GAIAGENESIS Engineering Preview — User Guide v0.1

**Status:** User guide for the executable engineering preview.  
**Capability class:** IMPLEMENTED / TESTED software workflow. The included geometry analysis is not CALIBRATED or VALIDATED.

## 1. What this preview is

The preview is a local-first browser application for authoring an enclosed-agriculture engineering project. It lets a user create a project, record requirements and environment conditions, assemble a typed component graph, define simple component envelopes, preserve design revisions, run a deterministic geometry/graph inspection, optionally execute the existing canonical elemental inventory-transfer ledger using user-specified constant fluxes, and compare run receipts.

The product has two planned connected environments:
- **Engineering Design:** physical system definition, component graph, geometry and requirements.
- **Biosphere Simulation:** resource/process models, biological dynamics, environmental coupling and time-dependent studies.

This preview implements a limited first portion of Engineering Design plus deterministic geometry/graph inspection and an optional canonical resource-accounting execution. It does not yet implement dynamic biological or environmental models and is not the full Biosphere Simulation environment.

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

The build requires Node.js 24.19.0 or newer. The workbench currently creates exact box and cylinder solids in a worker, renders them in a Three.js viewport, and exports STEP and binary STL. Its current output is a derived preview: it is **not yet persisted into the project's immutable design revisions**, and it does not create solver meshes or calculate physical performance.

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

The study checks project integrity and computes geometry. It can also apply an optional resource-accounting model containing a canonical state vector and user-specified fluxes. The accounting engine supports C, N, P, O and H2O elemental pools and audits conservation; it applies the supplied constant rates and does not infer biological rates. The packaged default UI example covers synthetic C, N, P, O and H2O pools and transfers. It produces an immutable JSON receipt with:
- run ID and timestamp;
- project, revision and scenario IDs;
- pinned input hashes;
- software version;
- preflight diagnostics;
- geometry report;
- optional resource-accounting result and input hash;
- explicit limitations;
- receipt SHA-256.

The receipt is not a biological simulation result. Its maturity is `IMPLEMENTED`.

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
| GET | `/api/projects/{id}/preflight` | Run preflight |
| GET | `/api/projects/{id}/geometry` | Calculate geometry report |
| POST | `/api/projects/{id}/runs` | Execute design inspection |
| GET | `/api/projects/{id}/runs` | List run receipts |
| GET | `/api/projects/{id}/compare?left={run}&right={run}` | Compare two geometry receipts |

The server is a local development service. The API is not a hardened multi-user production interface.

## 12. Known limitations

Not implemented in this preview:
- project-integrated parametric CAD (sketch constraints, assemblies, feature history, immutable revision persistence, CAD-to-solver mesh exchange); the separate optional workbench currently supports only box/cylinder solids and STEP/STL export;
- mesh generation, CFD, FEA, structural, hydrostatic or thermal solvers;
- hydraulic network pressure/flow solving from the design graph;
- dynamic biological growth, crop physiology, algal kinetics or gas-transfer models;
- fully coupled time-dependent algae–crop nutrient, carbon, oxygen and water dynamics;
- calibration, uncertainty quantification for this design inspection, or independent validation;
- model plug-in sandboxing, arbitrary user code execution or multi-user collaboration;
- role-based access, authentication or public deployment hardening.

The existing GAIAGENESIS accounting engines and upstream model adapters remain separate capabilities. AquaCrop v7.3 is pinned for soil-based field/ASAL scenarios and Energy Cascade Models for exploratory controlled-environment lettuce work; both have isolated smoke workflows but neither is yet wired into this preview or mapped into canonical resource fluxes. They are not automatically invoked by this design-inspection study.

## 13. Evidence and capability vocabulary

- **IMPLEMENTED:** code path exists.
- **TESTED:** specified software tests pass.
- **CALIBRATED:** model parameters have been fitted against appropriate observations with a documented method.
- **VALIDATED:** model performance has been independently assessed against suitable evidence for the stated application.

A passing software test is not biological calibration or engineering validation. Keep synthetic, assumed, measured, literature-supported and unknown inputs distinguishable.
