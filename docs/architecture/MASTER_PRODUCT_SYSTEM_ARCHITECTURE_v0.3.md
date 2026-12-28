# GAIAGENESIS — Master Product & System Architecture Expansion

**Document ID:** GAIAGENESIS-MASTER-PRODUCT-ARCH-003  
**Version:** 0.3 — Product and system architecture supplement  
**Status:** Proposed architectural baseline for implementation planning  
**Applies to:** GAIAGENESIS platform and all enclosed-agriculture project templates  
**Parent:** GAIAGENESIS Master Specification v0.2  
**Authority:** This supplement expands the product and platform architecture. It does not replace the existing scientific coupling, timing, evidence, validation or Chapter 15 repository decisions.

---

## 1. Executive definition

GAIAGENESIS is a **project-centric engineering design, modelling, simulation, analysis and decision-support platform specialised initially for enclosed agricultural systems**.

A user should be able to open GAIAGENESIS, create a project around an objective, define the environment and constraints, develop a physical system architecture, add components and connections, attach data, select or register computational models, run simulations, inspect results, compare design alternatives and build a traceable engineering specification.

The platform is not a single underwater-farm simulator, a fixed greenhouse calculator, a photobioreactor-only application, a general-purpose CAD replacement or a monolithic biological model. It is a governed environment connecting design artefacts, scientific evidence, engineering calculations, independent specialist models and user decisions through explicit, versioned contracts.

The initial domain is enclosed agriculture. The underlying project, design, data and model architecture must remain general enough to support other engineered systems and environments without hard-coding a single farm type.

### 1.1 Product promise

GAIAGENESIS must help a user answer five questions:

1. **What am I trying to build?** Define purpose, requirements, users, environment, constraints and system boundaries.
2. **What could the system be?** Explore architectures, components, geometry, materials, resource pathways and variants.
3. **What do I know about it?** Find, import, organise and assess datasets, parameters, equations, standards and model capabilities.
4. **How might it behave?** Execute appropriately scoped physical, biological, environmental, resource, control and integrated simulations.
5. **How strong is the evidence?** Inspect assumptions, uncertainty, model limitations, verification, calibration and validation evidence before relying on a result.

GAIAGENESIS assists engineering reasoning. It does not guarantee that a design is safe, biologically viable, economically feasible, compliant or ready to construct.

### 1.2 Product principles

- **Project-centric, not scenario-locked:** blank projects are first-class. Templates accelerate setup but never constrain the platform to a fixed list of system types.
- **Domain-specialised, architecture-general:** enclosed agriculture is the first domain; underwater and Kenyan arid/semi-arid cases are foundational demonstrations, not hard-coded limits.
- **Two connected work environments:** Engineering Design and Biosphere Simulation are distinct but exchange versioned geometry, parameters, boundary conditions and state definitions.
- **User modelling freedom:** users may bring their own code, equations, data and external tools. Models do not need to be rewritten in the platform's primary language.
- **Evidence before authority:** results expose model identity, assumptions, input provenance, execution profile, uncertainty and evidence status.
- **Composable, not monolithic:** capabilities are modules with stable interfaces. Optional integrations must not make the core unusable.
- **Reproducible by default:** every result links to exact project, design, model, dataset, configuration and software versions.
- **Progressive complexity:** guided workflows for new users; full parameter, equation, schema, code and solver inspection for advanced users.
- **Local-first and deployable:** lightweight editing and analysis should work on modest hardware where feasible; heavy computation may run on a workstation or remote worker.
- **No false completeness:** planned, mocked, unavailable, unverified, experimental and validated capabilities must be visibly distinguished.

### 1.3 Intended users

Project initiators and designers; agricultural and biological researchers; mechanical, structural, process, chemical and environmental engineers; modellers and software developers; data curators; reviewers and supervisors; and read-only collaborators.

The first usable release may support owner, editor and viewer roles. Fine-grained team permissions and approval workflows are later capabilities.

### 1.4 Product boundary

GAIAGENESIS owns project orchestration, engineering and biosphere data contracts, canonical units and state definitions, evidence/provenance records, workflow state, run manifests, result comparison and user experience.

Specialist tools may own geometry kernels, meshing, CFD, finite-element analysis, crop physiology, photobioreactor kinetics, climate modelling or optimisation. GAIAGENESIS integrates them through adapters and explicit artefact exchange; it does not claim ownership of their algorithms.

---

## 2. Project workspace and lifecycle

### 2.1 Project as the primary unit

A project is a versioned container for one design effort. It contains:

- project identity, description, owner and collaborators;
- objectives, requirements and acceptance criteria;
- environment and scenario definitions;
- system boundary and functional architecture;
- engineering design, components, geometry and variants;
- model registry and model configurations;
- data registry, datasets and transformations;
- simulation studies, runs, outputs and receipts;
- evidence claims, decisions, risks and documentation.

A project manifest references versioned artefacts rather than mutable global defaults.

### 2.2 Project creation

Users can start from:

1. a blank project;
2. a domain template;
3. a copy or revision of an existing project;
4. an imported design/model package.

Initial optional templates: underwater agriculture; terrestrial controlled-environment agriculture; arid/semi-arid agriculture; and generic custom systems.

Templates may include suggested subsystems, boundary conditions, model candidates and data sources. Every example value must be labelled illustrative until confirmed or replaced. A template is not hidden scientific truth.

### 2.3 Project lifecycle states

- **Draft:** scope and objectives being defined.
- **Concept:** candidate architectures exist; assumptions are substantial.
- **Exploration:** models and data are being assembled; ARCH_EXPLORE studies are permitted.
- **Engineering development:** design parameters, interfaces and analyses are being refined.
- **Verification:** software, numerical, interface and design checks are executed.
- **Calibration/validation:** designated calibration and independent evidence are applied to scoped claims.
- **Review:** a versioned design package is examined.
- **Released baseline:** a revision is frozen for a stated purpose and domain.
- **Archived:** retained for traceability.

Project lifecycle state is separate from model evidence status. A project can be in engineering development while individual components are validated within declared domains.

### 2.4 Workspace navigation

Primary areas:

1. Overview
2. Requirements
3. Environment and Scenarios
4. Engineering Design
5. Biosphere Simulation
6. Models and Integrations
7. Data and Evidence
8. Studies and Experiments
9. Results and Comparisons
10. Verification and Validation
11. Documents and Exports
12. Settings and History

Users must be able to navigate from a result to its run, model, parameter, dataset and design revision.

### 2.5 Requirements records

Each requirement has a stable ID, description, category, unit where relevant, source, rationale, priority, verification method, acceptance criterion and status. Requirements link to design elements, model variables, tests, studies and validation evidence. A requirement is not satisfied merely because a corresponding parameter exists.

---

## 3. Engineering Design Environment

### 3.1 Purpose

The Engineering Design Environment is where users define the physical system: arrangement, materials, dimensions, components, interfaces, connections and engineering questions.

It must support conceptual and parameterised design before detailed CAD. The first release must not pretend to recreate a complete commercial CAD package. It should provide structured system definitions, parameter tables, component relationships, basic geometry/visualisation where feasible, and reliable import/export boundaries.

### 3.2 Design maturity levels

1. **Objective and requirements:** goals, constraints, environment and performance measures.
2. **Functional architecture:** functions, flows, compartments, interfaces and subsystem boundaries.
3. **Component architecture:** component types, quantities, capacities and connections.
4. **Parameterised layout:** dimensions, positions, orientations, volumes, materials and routing.
5. **Engineering definition:** detailed geometry, drawings, loads, tolerances, bill of materials and specialist analyses.
6. **Prototype/as-built:** measured dimensions, installed equipment, sensor locations, deviations and operating configuration.

Different elements may have different maturity. A conceptual diagram must never be presented as a construction drawing.

### 3.3 Canonical design objects

The design data model must support:

- system;
- subsystem;
- assembly;
- component;
- typed port/interface;
- connection;
- compartment or volume;
- geometry object;
- material;
- equipment item;
- boundary condition;
- typed design parameter;
- design variant.

Every object has a stable identifier, type/version, label, parameter schema, provenance and links to requirements and model mappings.

### 3.4 Component library

Initial component categories:

- enclosures, frames, panels, windows, seals and hatches;
- tanks, reservoirs, pipes, ducts and manifolds;
- photobioreactors;
- crop beds, trays and hydroponic channels;
- pumps, valves, filters, separators and heat exchangers;
- lighting and optical surfaces;
- gas exchange, aeration and ventilation;
- sensors, actuators and controllers;
- water treatment and condensation;
- energy generation and storage;
- anchors, ballast and buoyancy devices;
- maintenance access and replaceable assemblies.

A library item is a typed template, not proof that a commercial component is available or suitable. Manufacturer data must include source, revision, operating conditions and usage constraints. Generic templates must distinguish user assumptions from manufacturer specifications.

### 3.5 Connections and topology

Connections are typed as:

- material flow: liquid, gas, slurry, biomass or solid;
- energy flow: electrical, thermal, mechanical or optical;
- mechanical connection;
- information flow;
- explicitly modelled biological transfer.

Each connection records source/destination ports, direction, quantity, units, capacity, operating envelope, losses, control elements and provenance.

Graph validation detects disconnected required ports, incompatible types, missing direction, invalid unit conversions, duplicate identifiers and unaccounted system boundaries.

### 3.6 Geometry and coordinate conventions

Use SI canonical units internally, with display-unit conversions. Define project and local coordinate frames, origin, axes and handedness. Geometry records must include source/revision, bounding dimensions, derived volume/area/mass properties, tolerances and geometry-to-model mappings.

The first implementation may support box, cylinder, sphere, plane and simple extrusion primitives, plus verified neutral-format imports. Do not claim arbitrary CAD editing, solid modelling or meshing until a corresponding engine is integrated and tested.

### 3.7 Geometry-to-model mapping

Geometry may provide compartment volume, exposed area, wall thickness, light path length, reactor diameter, pipe length, wetted area or structural span.

Every mapping records source object/revision, derived parameter and unit, derivation and assumptions, target model/schema, update behaviour and validation checks. Geometry changes mark dependent analyses stale; historical runs remain immutable.

### 3.8 Engineering analysis categories

Target categories include:

- preliminary structural loads and sizing;
- hydrostatic pressure and depth loading;
- buoyancy, displacement, ballast and stability;
- thermal resistance, capacity and transfer;
- fluid-network pressure loss and pump duty;
- gas handling and mass transfer;
- optical/light distribution;
- electrical loads and storage sizing;
- material compatibility and degradation screening;
- reliability and maintainability.

These are planned categories, not existing solvers. Implement only calculations with defined equations, units, tests and assumptions. High-consequence underwater, pressure, structural and electrical design requires qualified review and applicable standards. Software output is not certification.

### 3.9 Variants and engineering outputs

Variants branch without overwriting a baseline and record parent revision, changed parameters/components and rationale.

Comparisons expose parameter, topology, geometry, model, data, result and evidence differences. Multi-criteria comparisons disclose objectives, weights, constraints and normalisation; no unexplained composite score.

Exports may include system description, component register, parameter schedule, flow diagram, supported geometry, bill of materials, assumptions register, requirements matrix and analysis package.

---

## 4. Biosphere Simulation Environment

### 4.1 Purpose

The Biosphere Simulation Environment defines and executes computational representations of biological, chemical, physical, environmental and operational processes. It consumes versioned design parameters and scenario conditions but can also run a scientific model independently of detailed CAD.

### 4.2 Simulation study record

Each study records:

- question or hypothesis;
- project and design revision;
- scenario and boundary conditions;
- exact model versions;
- input parameters and sources;
- dataset IDs and transformations;
- execution profile and solver;
- initial state and simulation duration;
- coupling schedule and timestep;
- output variables and sampling;
- numerical checks, warnings and failures;
- run receipt and result artefacts;
- interpretation notes and limitations.

### 4.3 Simulation domains

- **Biological growth/productivity:** crop development, algal growth, biomass allocation, photosynthesis, respiration and harvest.
- **Gas/atmosphere:** CO₂/O₂/N₂ and water-vapour inventories, pressure, humidity, leakage, ventilation and gas/liquid exchange.
- **Water:** storage, circulation, irrigation, transpiration, condensation, drainage, treatment and losses.
- **Nutrients/chemistry:** elemental inventories, nutrient solution, uptake, waste, recovery and speciation where supported.
- **Thermal:** solar loading, ambient exchange, internal heat, conduction, convection and storage.
- **Energy:** generation, conversion, storage, demand, curtailment and unmet load.
- **Optical/light:** irradiance, photoperiod, attenuation, shading and lighting energy.
- **Hydraulic/process:** flow, residence time, pressure drop, mixing, pump duty and events.
- **Control/operations:** sensors, sampling, control laws, actuator limits, alarms, maintenance and disturbances.
- **Reliability/risk:** availability, failure modes, redundancy and maintenance assumptions.
- **Integrated system:** cross-domain exchanges with explicit ownership and conservation.

Projects activate only the domains needed for a question. Omitted domains and their likely relevance must be disclosed.

### 4.4 Model classes and evidence

Distinguish accounting, reduced-order, mechanistic, empirical, data-driven, external specialist and hybrid models. Model class is separate from evidence status.

ARCH_EXPLORE remains the initial execution profile. Any stricter profile requires its own specification and approval. A model completing a run does not thereby become scientifically valid.

### 4.5 Coupling and orchestration

The GAIAGENESIS coupling layer owns canonical shared state, units, time semantics and sign conventions. Models own their internal states and equations; adapters map native variables to canonical exchange variables.

Contracts define state ownership, quantities, units, signs, exchange interval, interpolation/aggregation, instantaneous/averaged/integrated/event semantics, conservation effects, validity range, missing-data behaviour, tolerances, tests and versions.

Adapters cannot invent missing fluxes or silently extrapolate beyond applicability. The orchestrator should support single-model, sequential and coupled runs; parameter sweeps; sensitivity; scenario comparisons; uncertainty propagation; seeded stochastic runs; and checkpoints where supported.

Isolated executions capture logs, exit status, runtime, resource use, hashes and receipts. Failure is structured and cannot be reported as success.

### 4.6 Outputs and safeguards

Outputs may include time series, states, fluxes, inventories, spatial fields, metrics, event logs, warnings, residuals, uncertainty and diagnostics. Variables carry name, description, unit, owner, sampling basis and provenance.

Visualisation is not the result itself. Reject invalid units and out-of-domain inputs; preserve raw outputs; report solver/convergence failures; distinguish numerical convergence from scientific validity; never promote evidence because a run completed; never let unvalidated models silently control real actuators.

---

## 5. Model Integration and User Model Ecosystem

### 5.1 Integration philosophy

Models remain independently versioned and may run locally, in containers, through services or on remote workers. GAIAGENESIS is a model host and orchestrator, not a language merger.

### 5.2 Model registration manifest

Every model declares:

- stable ID and name;
- publisher and source;
- immutable version/revision;
- licence;
- domain and model class;
- intended and excluded use;
- input/output schemas and units;
- state and time semantics;
- dependencies and platform constraints;
- determinism and resource requirements;
- limitations and applicability range;
- test evidence and adapter version;
- citations and provenance.

No model is ready for integrated execution until contract tests pass.

### 5.3 Integration patterns

1. In-process library for trusted, compatible lightweight code.
2. Subprocess adapter with versioned JSON input/output.
3. Containerised process with pinned image and resource declaration.
4. Authenticated, versioned local service.
5. Remote execution service with explicit data-transfer controls.
6. Manual import/export for tools without automation.

The Chapter 15 JSON runner remains the subprocess baseline. Large arrays and spatial data use file artefacts referenced by manifests, not oversized JSON payloads.

### 5.4 Adapter envelope

Retain the existing params/result pattern for compatibility, but production contracts should add contract version, request ID, model identity/version, schemas, units, execution context and structured diagnostics.

Requests carry parameters, initial state, scenario/boundaries, time configuration, data references and execution options. Responses carry status, result variables, units, time basis, diagnostics, warnings/errors, provenance and receipt.

The authoritative schema is versioned under schemas/. Do not silently replace v1; use an explicit migration.

### 5.5 User-created models

Minimum onboarding workflow:

1. Supply package and entry point.
2. Provide manifest and input/output schemas.
3. Declare units, time semantics, dependencies and limitations.
4. Implement an adapter or wrapper.
5. Run schema and contract tests.
6. Execute a known reference case.
7. Inspect diagnostics and provenance.
8. Register the model in the project/model library.

A future SDK can provide templates, typed helpers, validators, local runners and documentation generation. Initial user-created model support may require manual manifests and adapters.

### 5.6 Compatibility and existing integrations

Schema compatibility does not prove scientific compatibility. Review units, state meaning, boundaries, temporal resolution, species/crop identity, parameters, calibration domain and licence.

Classify integrations as experimental, contract-tested, runtime-tested or accepted for a specific use.

The existing repository integration limitations remain binding and must be visible in the registry/UI: SIMOC GPL-3.0 redistribution review and canonical mapping; PBR Digital Biosphere licence absence at pinned revision; PBR CO₂ transfer restriction pending carbonate specification; PBR-03 species specificity; read-only PBR-05; PBR-06 inventory-ledger scope; CNW-Grass domain limitations and pending runtime; and other linked tools whose integration scope remains pending.

---

## 6. Data Engine and Evidence Repository

### 6.1 Data classes

Manage raw and processed observations; published parameters; environmental time series; geographic/climate data; equipment/material specifications; model inputs; calibration and independent validation datasets; user measurements; synthetic data; and derived variables.

### 6.2 Dataset metadata

Each dataset records ID/title/description, creator/source/citation, version and dates, licence, format/size/checksum, variables/units/dimensions/time and coordinate conventions, sampling method, location/context, organism/strain/cultivar/stage/treatment where relevant, quality/missingness, transformations, uncertainty, intended role, applicability and exclusions.

### 6.3 Acquisition and quality control

Start with manual uploads, then add connectors to open repositories and APIs. Respect terms, rate limits, authentication and licences. Public access is not public-domain permission.

Validate structure, units, fields, timestamps, coordinates, duplicates, missing values and ranges. Preserve raw files; assign new IDs to cleaned/derived data and record lineage. Basis conversions (wet/dry mass, concentration/inventory, elemental/compound mass, area/volume) record factors and assumptions.

### 6.4 Synthetic data and evidence claims

Synthetic data support software tests, UI development and controlled exploration; label them with method, seed and parameter source. They are not independent biological validation evidence.

A claim record contains claim, scope, supporting and contrary evidence, source quality, applicability, uncertainty, reviewer notes and status. A paper may support a parameter estimate without validating an integrated model.

---

## 7. Analysis, Optimisation and Decision Support

Analysis services include parameter/unit inspection, time-series and spatial exploration, conservation reports, sensitivity, uncertainty, scenario/variant comparison, threshold checks, feasibility screening, Pareto analysis where implemented and reproducible reporting.

Optimisation is a later capability using declared objectives, variables, constraints, bounds, model versions and methods. Objectives may include productivity, resource efficiency, reliability, mass, energy, water, maintainability, cost and operational burden.

Expose trade-offs, feasibility violations, convergence, search coverage, weight sensitivity and local/global limitations. Results remain conditional on model validity.

Decision records capture question, alternatives, criteria/weights, model/data/design versions, results/uncertainty, assumptions, selected option/rationale, contrary evidence, unresolved concerns and approval history. Assistance may draft records but cannot fabricate approval.

---

## 8. Assistance and Guidance Layer

An embedded engineering/scientific guide should help users:

- decompose objectives into requirements;
- discover relevant models and datasets;
- identify missing parameters and boundary conditions;
- check units, schemas and component compatibility;
- explain diagnostics and model limitations;
- detect out-of-domain inputs;
- compare design alternatives;
- draft test and validation plans;
- generate traceable reports;
- scaffold custom model adapters.

It is not an autonomous engineer or substitute for professional sign-off.

Assistant-generated changes to design, data or model configuration must be previewable and attributable. High-impact changes require explicit confirmation. The assistant must not silently overwrite baselines, alter scientific assumptions, promote evidence status, approve safety-critical designs or control physical actuators.

Responses distinguish project facts, sourced facts, model outputs, calculations, user assumptions, suggestions and unknowns.

---

## 9. User Interface and Interaction Architecture

### 9.1 Application shell

Provide a project switcher/global search; left project navigation; central context-sensitive workspace; optional inspector for selected-object parameters/evidence/dependencies; run/notification/status area; command palette; and visible project revision/execution context.

Panels should be resizable/collapsible. Mobile layouts use drawers and preserve save/status visibility.

### 9.2 Workspace modes

- **Overview:** summary, requirements, revisions, risks and next actions.
- **Architecture:** block diagrams, subsystem tree and typed connections.
- **Design:** component catalogue, parameter editor, layout/geometry and inspector.
- **Simulation:** model selection, study configuration, run controls and status.
- **Results:** plots, tables, supported spatial views, comparisons and diagnostics.
- **Evidence:** sources, datasets, assumptions, model cards and validation records.
- **Documentation:** reports, traceability and exports.

### 9.3 Interaction rules

Editable values display units and validation. Inputs show source/default/assumed status and range where known. Invalid changes are explained. Jobs show queued/running/completed/failed and safe cancellation where supported.

Results link to exact configurations. Destructive actions require confirmation and preserve history. Autosave indicates saved/pending/failed. Core workflows support keyboard navigation and accessible labels. Colour is not the only status signal. Empty states explain next actions rather than presenting fabricated results as real.

### 9.4 Visualisation semantics

Visuals may show topology, component trees, parameterised geometry, time series, resource flows, supported thermal/optical/spatial fields, design comparisons and evidence lineage.

Every visual declares whether it is schematic, geometry-derived, simulated, measured or illustrative. A 3D render is not structural analysis; animated flow is not proof of CFD.

---

## 10. Platform Architecture and Deployment

### 10.1 Logical modules

- Project Service
- Engineering Design Service
- Biosphere Simulation Service
- Model Registry and Adapter Runtime
- Data and Evidence Service
- Orchestration Service
- Analysis Service
- Reporting Service
- Assistance Interface
- User Interface

These are logical boundaries, not a requirement for ten microservices. Start with a modular monolith and isolated subprocess execution; extract services only for justified deployment, security or scaling needs.

### 10.2 Core and optional dependencies

Core remains installable without every upstream tool, optional scientific library, CAD engine or remote service. Keep core dependencies small and pinned. Heavy solvers are optional extras or isolated runtimes. Missing optional models must not block project creation, editing or core accounting.

### 10.3 Deployment targets

Support:

- local workstation;
- mobile companion for lightweight review/editing and remote job submission;
- remote compute worker;
- hybrid phone/tablet plus workstation/cloud;
- offline cached project use.

The source Git repository remains authoritative for code. Project data and run artefacts require a separate storage/synchronisation policy; do not put large binaries and generated results indiscriminately into Git.

### 10.4 Resource-aware execution and storage

Model manifests declare CPU, memory, disk, accelerator and runtime requirements where known. The scheduler checks capacity before expensive jobs.

Storage requires versioned text configuration/schemas; structured metadata; file/object storage for datasets, geometry, logs and large outputs; hashes; backup/restore; and migration policies. Filesystem-backed JSON manifests are acceptable initially; adopt a database when query, collaboration or concurrency justify it.

### 10.5 Security

External model code is untrusted. Isolate execution and bound time, memory, CPU, filesystem and network access where possible. Never store secrets in project manifests or logs. Remote execution requires authentication, encrypted transport, access control and auditable transfer.

Validate uploads and never execute uploaded scripts automatically. Record model origin/licence before shared distribution.

---

## 11. Cross-Environment Contracts and Shared Data Model

### 11.1 Design-to-simulation contract

Engineering Design exports a versioned snapshot of component IDs, topology, geometry-derived values, material properties, boundaries and parameter provenance.

Simulation consumes only fields declared by model contracts. Each run pins the exact design snapshot; edits create new revisions and never rewrite historical runs.

### 11.2 Simulation-to-design feedback

Results may link to design objects: pump duty to pump; reactor thermal state to reactor geometry; crop area/light requirement to growing compartment; resource bottleneck to process connection; load estimate to support/enclosure.

Feedback is advisory until accepted. No automatic physical redesign without an explicit change operation.

### 11.3 Units and identifiers

SI is the internal default. Values carry dimensions and units; dimensionless quantities declare their meaning. Absolute temperature differs from temperature difference. Concentration, inventory, flux, rate and cumulative quantity remain distinct.

Conversions that change basis require volume, density or composition and record the calculation.

Stable IDs are required for projects, revisions, requirements, systems, components, ports, connections, parameters, models, datasets, studies, runs, results, claims, evidence and decisions.

### 11.4 Change impact

Changes to design, model, dataset, parameter, schema or solver trigger dependency checks. Historical runs remain immutable but are marked as not representing the current baseline. Reports identify the revision used. Dependency graphs identify results requiring rerun.

---

## 12. Verification, Validation, Safety and Quality Gates

### 12.1 Verification layers

1. Schema and type validation.
2. Unit and dimensional validation.
3. Component and connection contract tests.
4. Adapter contract and runtime tests.
5. Unit tests for equations and numerical methods.
6. Conservation and invariant tests.
7. Solver convergence and timestep refinement.
8. Integration tests across connected modules.
9. Scenario regression tests.
10. Reproducibility tests using pinned inputs.
11. Independent comparison and experimental validation where evidence exists.

### 12.2 Release gates

A feature is not complete because it appears in the UI. Each release candidate must pass installation, project creation/load/save, schema validation, deterministic core run, failure-path tests, provenance/receipt generation, export/readback and documented limitations.

Integrated biological claims require independent domain-appropriate evidence and declared acceptance criteria.

### 12.3 Safety boundary

GAIAGENESIS is initially a design/research decision-support platform. It is not a certified life-support controller, safety interlock, pressure-vessel design authority or autonomous agricultural control system.

PBR-05 remains read-only as specified. Physical actuator integration is excluded from the initial release. Safety-critical design requires applicable standards, competent engineering review, hazard analysis and independent verification.

### 12.4 Failure handling

Failures are explicit, typed and attributable: invalid input, missing dependency, unavailable model, adapter failure, timeout, resource exhaustion, solver failure, conservation violation, provenance failure or user cancellation.

Partial results are labelled partial and cannot be mistaken for completed runs. Preserve logs and diagnostic context without leaking secrets.

---

## 13. Documentation, Reporting and Export

Generate project briefs, requirements matrices, system architecture descriptions, component schedules, parameter tables, model cards, dataset catalogues, simulation protocols, run receipts, conservation reports, uncertainty/sensitivity reports, design comparisons, evidence matrices and decision records.

Reports identify project/design revision, model/data versions, execution profile, status labels, assumptions, exclusions, limitations and generation timestamp. A report is a derived artefact linked to source records, not a replacement for them.

---

## 14. Non-Functional Requirements

- **Correctness:** dimensional correctness, explicit ownership and reproducible calculations.
- **Reliability:** deterministic failure states, no silent data loss and recoverable project files.
- **Performance:** responsive editing independent of heavy solver execution; asynchronous jobs for long tasks.
- **Portability:** documented Python/runtime support and isolated optional tool environments.
- **Maintainability:** typed contracts, package boundaries, tests, migration notes and contributor guidance.
- **Observability:** structured logs, run receipts, diagnostics and resource/runtime reporting.
- **Accessibility:** keyboard operation, readable status and responsive layouts.
- **Interoperability:** documented schemas and open, well-defined export formats where feasible.
- **Security:** least privilege, dependency pinning, untrusted-code isolation and secret hygiene.
- **Scientific integrity:** provenance, uncertainty, applicability and status labels on claims/results.

---

## 15. Staged Implementation Strategy

### Stage A — Product Foundation

Deliver project manifest and filesystem persistence; project create/open/save; requirements and scenario records; component/system graph data model; model/data registries; stable IDs and revision snapshots; basic responsive application shell; and export/import of a project package.

**Acceptance:** a user can create a blank project, save it, close/reopen it, define objectives/requirements, create a system/subsystems/components and export a traceable project package without any optional model installed.

### Stage B — Engineering Design MVP

Deliver component catalogue, typed ports/connections, parameter inspector with units, graph validation, design variants, simple parametric geometry and basic architecture presentation where reliable.

**Acceptance:** a user can define an enclosed agricultural system from components, connect resource/process pathways, inspect dimensions and capacities, validate graph consistency and compare two revisions.

### Stage C — Biosphere Simulation MVP

Expose existing GAIAGENESIS accounting, network, reaction, coupling and scenario functions through project studies. Deliver model selection, parameter configuration, run orchestration, status/diagnostic handling, receipts, result tables/plots and conservation reports.

**Acceptance:** a project can run a reproducible ARCH_EXPLORE accounting/coupling study, inspect inputs/outputs and trace results to exact design/configuration/model revisions. Synthetic fixtures remain visibly synthetic.

### Stage D — Design/Simulation Bridge

Map component parameters and geometry-derived quantities into simulation inputs; map result metrics back to design objects as advisory evidence; detect stale runs after design changes.

**Acceptance:** changing a reactor volume creates a new design revision, updates a new run's inputs, and leaves prior run artefacts unchanged.

### Stage E — External Model Ecosystem

Harden adapter contracts, model manifests, isolated execution, dependency checks and runtime receipts. Integrate only tools whose identity, licence, runtime and scope have been reviewed.

**Acceptance:** a user can register a simple custom model, pass contract tests, run a reference case and inspect provenance without changing GAIAGENESIS core source.

### Stage F — Data and Evidence

Deliver dataset upload/catalogue, source/licence/provenance metadata, unit validation, transformation lineage, evidence claims and source-linked reports.

**Acceptance:** a model parameter can be traced to a dataset/source and its applicability and uncertainty displayed.

### Stage G — Advanced Engineering and Scientific Fidelity

Add selected structural, thermal, hydraulic, optical, energy and crop/biological models based on validated requirements, equations, available solvers and evidence. Calibrate against suitable data and validate against independent data. Each model receives its own acceptance criteria and domain statement.

### Stage H — Assistance, Optimisation and Collaboration

Add context-aware assistance with user approval, multi-objective optimisation, collaboration, permissions, review workflows, remote execution and richer visualisation after core workflows are stable.

---

## 16. First Working Release and Immediate Build Target

### 16.1 Scope discipline

The complete GAIAGENESIS vision is the long-term target. A short implementation session can produce a coherent, testable vertical slice—not a mature CAD kernel, validated multiphysics engine, biological digital twin, cloud service and complete AI engineering suite.

### 16.2 Minimum working release

The first working release should be a project workspace connected to the existing tested computational core. It must include:

1. Application launches locally in a supported Python environment.
2. New project, open project, save project and export project package work.
3. Project overview, objectives, requirements and scenario can be edited.
4. User can create a system, subsystems, components, parameters and typed connections.
5. Basic architecture/flow view reflects the stored project graph; no fake 3D solver claims.
6. Existing validate, network, reaction and couple commands can be invoked through a stable application service.
7. Simulation study stores exact input/configuration and produces a run record and receipt.
8. Results show status, key outputs, conservation diagnostics and provenance.
9. Design edits create new revisions; historical runs remain immutable.
10. Tests cover project persistence, schema/unit validation, graph validation, core run integration and failure handling.
11. README documents installation, launch, workflows, limitations and supported runtime.

### 16.3 Explicitly out of scope for the first release

Unless already available and verified: arbitrary CAD editing; finite-element analysis; CFD; structural certification; calibrated crop growth; full ecosystem dynamics; cloud collaboration; remote execution service; autonomous AI design; real-time sensor ingestion; and actuator control.

---

## 17. Initial Project Templates and Demonstration Cases

Templates are optional examples over the generic project model.

### 17.1 Underwater agriculture

Declare external water conditions, depth/pressure boundary, light attenuation, enclosure/anchoring interfaces, crop compartment, algal processing module, gas/water/nutrient/thermal/energy loops, maintenance and access assumptions.

### 17.2 Kenyan arid and semi-arid agriculture

Declare ambient temperature, solar variability, dust, wind, humidity, water availability, cleaning/maintenance and energy/storage profiles.

Both instantiate the same generic architecture without forcing identical hardware or biology.

### 17.3 Mars

Mars remains a secondary closure-rigor template, not a primary product demonstration.

A blank custom project must remain first-class and must not require any of these templates.

---

## 18. Overall Platform Acceptance Criteria

- A user can start a blank project without selecting a predefined agricultural scenario.
- Projects preserve independent design revisions, requirements, datasets, models, studies and results.
- Engineering Design and Biosphere Simulation exchange versioned, typed data through documented contracts.
- Users can integrate a custom model without modifying GAIAGENESIS core, subject to the adapter contract.
- Users can attach data and trace parameter provenance, units, licence and applicability.
- Every run is reproducible from its manifest to the extent supported by the model and environment.
- Every result identifies model, dataset, design revision, execution profile, status, warnings and limitations.
- Invalid units, missing required inputs, failed adapters and conservation violations are visible and cannot be reported as successful completion.
- Optional models do not block core project workflows.
- Mobile and desktop workflows are differentiated honestly by capability and resource requirements.
- No interface implies that conceptual geometry, a successful software test or an ARCH_EXPLORE run establishes physical safety or biological validation.

---

## 19. Decisions, Assumptions and Unresolved Questions

### 19.1 Agreed product direction

- GAIAGENESIS is a project-centric design and simulation platform.
- Engineering Design and Biosphere Simulation are connected principal environments.
- Users may create blank projects and custom models.
- Public and user-supplied data should be usable with provenance.
- The platform offers analysis and engineering/scientific assistance.
- Enclosed agriculture is the initial specialisation, not the only possible project type.

### 19.2 Proposed implementation decisions

- Modular monolith before microservices.
- Filesystem/JSON project persistence for the first vertical slice.
- Responsive web-style interface.
- Typed component graph.
- Versioned project snapshots.
- Subprocess JSON adapters.
- Optional specialist runtimes.

### 19.3 Open decisions to resolve through implementation and evidence

- Exact UI framework.
- Geometry kernel and supported neutral formats.
- Persistence backend after MVP.
- Project-package format.
- Model SDK design.
- Remote worker protocol.
- Team permission model.
- First structural, thermal and hydraulic solver integrations.
- Crop physiology model selection.
- Model-specific validation criteria.

These unresolved decisions do not block the first project-workspace vertical slice. They must not be silently resolved by hard-coding assumptions into core data structures.

---

## 20. Governance and Change Control

This Master Specification remains the authoritative architecture source. Detailed contracts may live in dedicated coupling, timing, geometry, adapter, data, UI and validation specifications, but they must link back to this document and must not contradict it.

Changes to locked commitments require an explicit decision record, rationale, impact analysis and revision entry. Implemented code must reference relevant requirement/contract IDs. Each implementation task ends with a receipt identifying changed files, tests, results, limitations and next dependencies.

Do not label an item complete solely because its interface exists. Keep software implementation status, model evidence status and project lifecycle state separate.

### 20.1 Feature and evidence vocabulary

| Status | Meaning | Minimum evidence |
|---|---|---|
| PLANNED | Specified but not implemented | Requirement and design notes |
| IMPLEMENTED | Code/interface exists | Code reference and basic execution |
| TESTED | Declared software tests pass | Test report and environment |
| CONTRACT-TESTED | Adapter/model interface conforms to schema and behavioural contract | Contract test receipt |
| RUNTIME-TESTED | External tool actually executed in declared environment | Runtime receipt, versions and logs |
| CALIBRATED | Parameters fitted to identified calibration data | Dataset, method, objective and uncertainty |
| VALIDATED WITHIN DOMAIN | Independent evidence supports a scoped claim | Predeclared criterion, independent data and domain statement |
| UNAVAILABLE / BLOCKED | Dependency, licence, environment or evidence prevents use | Reason and recovery condition |

---

## 21. Final Architectural Statement

GAIAGENESIS is to be built as a modular, project-centric engineering platform that lets users start with an objective or a blank workspace, develop a physical enclosed-agriculture system in an **Engineering Design Environment**, connect that design to a **Biosphere Simulation Environment**, use public and user-supplied datasets, integrate external and custom computational models, analyse and compare alternatives, and receive traceable scientific and engineering assistance.

The platform is not limited to underwater farms or desert greenhouses; those are foundational application domains that exercise a reusable architecture. Its value is the governed connection between design, models, data, simulation, evidence and decisions.

---

## Appendix A — Minimum Project Artefact Structure

```text
project/
  project.json
  requirements/
  scenarios/
  design/
    system.json
    components/
    geometry/
    variants/
  models/
    registry.json
    manifests/
  data/
    registry.json
    raw/
    processed/
  studies/
    study.json
    configs/
  runs/
    run-manifest.json
    receipts/
    outputs/
    logs/
  evidence/
    sources/
    claims/
  decisions/
  reports/
  history/
```

Large raw data and generated outputs may be stored outside Git with content hashes and manifest references. The project package must document missing external artefacts and provide a validation command.

## Appendix B — Relationship to Existing Master Specification

This supplement expands the product, application and platform architecture. It does **not** relax or supersede the existing commitments concerning:

- coupled algae–crop resource cycle as the architectural core;
- canonical C/N/P/O/H₂O state vector and positive source-to-destination flux convention;
- explicit external inputs/outputs and conservation audits;
- timing as a first-class concern;
- scenario-specific boundary conditions;
- evidence provenance and IMPLEMENTED / TESTED / CALIBRATED / VALIDATED distinctions;
- ARCH_EXPLORE versus validated, species-specific claims;
- monorepo as container rather than code-level fusion;
- immutable upstream tool revisions and adapter boundaries;
- Git repository as authoritative code source, with flash storage used only for portable backup/transfer.

Any conflict must be resolved through a recorded decision before implementation.


---

# Architecture Expansion II — Detailed Product Behaviour, Contracts and Build Blueprint

The following sections make the v0.3 architecture more operational. They specify expected behaviour, object contracts, workflows, interface responsibilities and acceptance tests. They are additions to the architecture, not claims that these capabilities already exist in the repository.

## 22. Canonical User Workflows

### 22.1 Workflow A — Start a new project from a blank workspace

**Goal:** A designer with an idea that does not match a supplied template can begin without being forced into a predefined system type.

1. User selects **New Project → Blank Project**.
2. Application requests a project name and optional short description. Other fields can be completed later.
3. System creates a stable project ID and initial revision.
4. User enters an objective in natural language or structured form.
5. Application offers to convert the objective into draft requirements. Each generated requirement is explicitly marked proposed and requires user review.
6. User defines the system boundary: what is inside the system, what is outside, and which exchanges cross the boundary.
7. User adds one or more environments/scenarios, without requiring a domain template.
8. User opens Engineering Design and adds functional blocks or components.
9. User opens Biosphere Simulation and selects a suitable model only if a relevant model exists.
10. Application reports missing information and offers a completion checklist.

**Required behaviour:** project creation must not depend on a simulation model, internet access, a template, a CAD engine or an AI service. The user must be able to save an incomplete project.

### 22.2 Workflow B — Start an underwater agriculture project

1. Create a project from the underwater agriculture template or blank project.
2. Define deployment concept and operating context: submerged or surface-supported, intended depth range, external water conditions, light environment, access and maintenance concept.
3. Declare system compartments: external environment, enclosure, crop compartment, algal processing compartment, water treatment, gas handling, energy and storage.
4. Define interfaces and flows between compartments.
5. Add candidate components with provisional geometry and capacities.
6. Register the source and confidence of each environmental and component parameter.
7. Create a design revision and an ARCH_EXPLORE study.
8. Run only the models whose input contracts are satisfied.
9. Review hydrostatic, buoyancy, thermal, resource and biological outputs separately; absent solvers must be shown as unavailable.
10. Produce a design review package with open risks and unresolved assumptions.

No template value should imply that a particular depth, pressure boundary, material, crop or enclosure is safe. The template is a structured starting point, not an approved design.

### 22.3 Workflow C — Start a Kenyan arid/semi-arid agriculture project

1. Define location/context at the resolution needed by the study; avoid requiring precise coordinates if a regional climate profile is sufficient.
2. Define ambient temperature, solar resource, dust, wind, humidity, water availability, seasonal variation, maintenance constraints and energy storage assumptions.
3. Define enclosure, crop production, algal processing, water recovery, cooling/ventilation and energy subsystems as appropriate.
4. Attach measured, published or public climate data with provenance and time coverage.
5. Identify gaps between available environmental data and required model inputs.
6. Create alternative configurations, for example different shading, thermal mass, water recovery or energy-storage assumptions.
7. Run bounded studies and compare resource demand, thermal response and operating envelopes.
8. Document the limits of extrapolation from the selected data and models.

The workflow must not presume that regional datasets describe the microclimate at a specific installation site.

### 22.4 Workflow D — Import or register a user-created model

1. User opens Models → Register Model.
2. Selects a supported integration type: subprocess, container, local service or manual input/output package.
3. Supplies a model manifest, source/version identity, licence, dependencies, intended use and limitations.
4. Defines input and output schemas, units, dimensions and time semantics.
5. Supplies a runner or adapter that implements the selected protocol.
6. Runs schema validation and contract tests in an isolated environment.
7. Executes a reference case with known expected behaviour.
8. Reviews warnings, execution logs and provenance.
9. Registers the model as experimental or contract-tested; runtime testing is recorded separately.
10. Selects the model for a project study.

A model must not enter the trusted model catalogue merely because it imports successfully. A successful test fixture proves only the behaviour covered by that test.

### 22.5 Workflow E — Use public or acquired data

1. Search or upload a dataset.
2. Inspect metadata, licence, source and applicability.
3. Map source columns/variables to canonical names and units.
4. Preview time ranges, missingness, outliers and quality flags.
5. Apply documented transformations to a derived dataset.
6. Select whether the dataset is exploratory, calibration, verification or independent validation data.
7. Link parameters and study inputs to the dataset.
8. Preserve the raw original and transformation lineage.

A dataset must not be assigned to independent validation if it has already been used to fit the same parameters or select the same model configuration.

### 22.6 Workflow F — Compare two design alternatives

1. Create a branch/variant from a known baseline.
2. Change explicitly selected components or parameters.
3. Run the same study protocol against each variant where comparability is meaningful.
4. Verify that model, dataset, solver settings, boundary conditions and execution profile are identical or disclose differences.
5. Compare outputs, constraint violations, uncertainty and evidence coverage.
6. Record the decision and its rationale.

The comparison engine must identify non-comparable runs rather than present misleading side-by-side metrics.

---

## 23. Detailed Project Data Model

### 23.1 Project manifest

The project manifest is the root index. It should contain at least:

- schema version;
- project ID;
- project name and description;
- created/modified timestamps;
- owner and collaborators where supported;
- current baseline revision;
- project lifecycle state;
- domain tags, which are descriptive rather than restrictive;
- references to requirements, scenarios, design, models, data, studies, runs, evidence and decisions;
- storage references and checksums for external artefacts.

The manifest should not contain large datasets, solver output arrays, secrets or duplicated source code.

### 23.2 Revision model

A revision is an immutable snapshot or a manifest referencing immutable child artefacts. It records revision ID, parent revision, author, timestamp, change summary, changed object IDs and schema version.

The current working state may be mutable, but every executed study must pin an immutable revision. A run against a mutable working directory without a snapshot is not reproducible enough for an authoritative result.

### 23.3 Object identity

Use stable opaque identifiers rather than labels as primary keys. Labels can change; identifiers should not. Imported external IDs are retained as source identifiers, not used as globally unique internal IDs without namespace qualification.

### 23.4 Typed parameter record

A parameter record should include:

- parameter ID and canonical name;
- owner object ID;
- scalar/vector/matrix/table/time-series data type;
- value or artefact reference;
- unit and physical dimension;
- basis (per mass, per volume, per area, per time, per organism, etc.);
- origin: user-entered, source-derived, model-default, computed or synthetic;
- evidence/source reference;
- uncertainty representation where known;
- valid range and applicability notes;
- status and review history.

Do not use an untyped floating-point value where its unit or basis changes the physical meaning.

### 23.5 Port and connection contract

A port declares owner component, direction (input/output/bidirectional), domain (material, energy, mechanical, information), medium/quantity type, unit compatibility, allowed connection cardinality, operating range and required/optional status.

A connection declares source port, destination port, transfer type, nominal and maximum capacity if known, direction, control elements, losses/efficiency model reference, and whether the connection crosses the system boundary.

The graph validator checks compatibility but does not infer unmodelled physical behaviour. A valid graph is topologically consistent, not necessarily physically feasible.

### 23.6 Component instance versus component definition

A component definition is a reusable template with a schema and default metadata. A component instance is a specific use in a project with its own ID, parameter values, geometry, source references and revision history.

Editing a library definition must not retroactively change existing component instances. Instances may explicitly adopt a newer definition revision through a migration operation.

---

## 24. Engineering Design Semantics and Required Checks

### 24.1 System boundary and external exchange

Every project declares the system boundary at the level appropriate to the analysis. External exchanges include mass, energy, information and mechanical loads. Exchanges must be classified as input, output, storage change or internal transfer.

A conservation audit cannot be interpreted without knowing the boundary and included inventories. If a process is outside the model, represent its effect as an explicit external term or state that it is excluded.

### 24.2 Compartments and inventories

A compartment is a physical or logical volume in which a defined set of inventories can be tracked. It has geometry or an abstract volume definition, contents, boundaries, ports and environmental conditions.

Compartment identity is independent of a particular model's internal state naming. Adapters map native model states to canonical compartment/resource definitions.

### 24.3 Geometry parameter classes

Distinguish:
- user-defined dimensions;
- imported geometry measurements;
- calculated geometric properties;
- model-specific effective geometry;
- tolerances and manufacturing allowances.

Calculated values retain their formula and input references. If geometry is simplified for a model, store the simplification and its intended use.

### 24.4 Material properties

Material records should identify property, value, unit, temperature/moisture/pressure basis, source, test method, uncertainty and applicability. Properties can be anisotropic, temperature-dependent or process-dependent; do not force every material into a single constant value.

A material compatibility statement must identify the medium, temperature, concentration, exposure duration and evidence source. Generic material names do not prove compatibility.

### 24.5 Preliminary engineering calculations

Each calculation module must specify:
- governing equations and reference;
- assumptions and idealisations;
- input/output schema and units;
- valid parameter range;
- numerical method;
- uncertainty treatment;
- verification cases;
- excluded phenomena;
- warning thresholds and failure conditions.

The result must state whether it is screening-level, preliminary sizing, detailed analysis or validated within a stated domain. Do not call a screening estimate a design verification.

### 24.6 Underwater-specific engineering checks

Potential future checks include external hydrostatic pressure, differential pressure, collapse/buckling screening, buoyancy and ballast, tether/anchor loads, wave/current loads, corrosion and biofouling exposure, optical attenuation, thermal exchange with surrounding water, access and recovery.

Each requires appropriate geometry, environmental loads, material data, boundary conditions and a defensible method. No generic formula should be promoted to a certified pressure-vessel or subsea structural design tool.

### 24.7 Arid/semi-arid-specific engineering checks

Potential checks include solar heat gain, envelope heat transfer, shading, dust deposition and cleaning interval assumptions, water storage and recovery, ventilation/cooling duty, thermal mass, energy storage and seasonal resource balance.

Dust and maintenance effects should be parameterised as uncertain degradation/availability factors until supported by site-specific evidence.

---

## 25. Biosphere Model Semantics

### 25.1 Biological entity identity

Biological records must identify organism, strain/cultivar where known, life stage, growth form, culture system, environmental conditions and source. Species-level names alone may be insufficient to establish parameter compatibility.

Parameters must not be transferred between strains or cultivars without explicit evidence and an applicability decision.

### 25.2 Biological process records

A process record declares input substrates, output products, stoichiometry or empirical relationship, rate law if present, limiting conditions, environmental dependencies, time scale, state ownership and source.

Stoichiometric accounting and kinetic prediction are different capabilities. A balanced reaction does not establish a realistic reaction rate.

### 25.3 Resource pools and canonical state

The existing canonical elemental state vector C/N/P/O/H₂O remains a shared accounting layer. Model-specific pools may include dissolved inorganic carbon species, dissolved oxygen, gas-phase species, biomass fractions, nutrient species and water compartments.

Mappings must preserve elemental totals where appropriate and state any unresolved chemistry. Do not collapse chemically distinct species into a single pool when the selected process depends on speciation.

### 25.4 Algae–crop coupling

The architecture supports algae and crop modules exchanging explicitly defined resources and products. The coupling contract must distinguish:
- gross production;
- respiration and consumption;
- harvested biomass;
- transfer to crop;
- nutrient uptake and release;
- dissolved/gas exchange;
- water transfer and loss;
- external supplementation and waste removal.

A synthetic transfer path is an accounting fixture only. It must not be interpreted as a species-specific production, uptake or transfer rate.

### 25.5 Temporal coupling

Every model declares time units, start/end convention, timestep or event semantics, output sampling and state update semantics. A receiving model must know whether a value is instantaneous, interval-averaged, interval-integrated or event-triggered.

A multi-rate schedule must define how slower models receive aggregated fast-model outputs and how faster models receive slower-model state updates. Conservation across exchange intervals must be checked. No implicit interpolation is permitted without a declared method.

### 25.6 Biological rhythms and operational events

Where applicable, model photoperiod and circadian phase explicitly. Distinguish clock time, elapsed simulation time and biological phase. Harvest, dilution, nutrient replenishment, cleaning, maintenance and disturbance are events with timestamps and event ordering.

Event ordering must be deterministic when two events occur at the same simulated time. The model contract states whether an event occurs before or after continuous state integration for that interval.

### 25.7 Model applicability

For each biological parameter and output, identify species/strain, environmental range, reactor/cultivation mode, growth stage, measurement basis, temperature/light/nutrient context and data source. Out-of-domain inputs trigger warnings or fail-closed behaviour according to severity.

---

## 26. Data Pipeline and Scientific Provenance — Detailed Requirements

### 26.1 Data ingestion stages

1. Acquisition or upload.
2. Immutable raw storage.
3. Metadata extraction and user confirmation.
4. Structural and semantic validation.
5. Unit and basis normalisation.
6. Quality assessment.
7. Transformation and derived dataset creation.
8. Dataset approval for a declared use.
9. Linking to parameters, model runs and claims.

Every stage records actor/tool, time, version, inputs, outputs and warnings.

### 26.2 Source hierarchy

The platform may help users rank sources by relevance and quality, but it must not assume that a publication is automatically correct or that a public dataset is suitable.

Record source type (peer-reviewed paper, standard, technical report, manufacturer datasheet, government dataset, repository, field measurement, expert judgement or other), publication/version, methods, sample size where known, context, limitations and independent review status.

### 26.3 Parameter provenance

A parameter provenance chain should show:
source → extracted value → unit/basis conversion → uncertainty → applicability decision → model configuration → run.

If the user changes a value manually, retain the previous value and record the reason. Do not overwrite the source-derived value.

### 26.4 Data quality flags

Use explicit flags such as raw, parsed, unit-checked, quality-reviewed, transformed, incomplete, suspect, excluded and approved-for-declared-use. These are data lifecycle flags, not scientific validation statuses.

### 26.5 Calibration and validation separation

Calibration datasets are used to estimate parameters. Validation datasets are held independent for evaluating predictions against predeclared criteria. Verification tests whether the implementation correctly solves the specified equations. These three activities must have separate records.

A model can be verified but uncalibrated; calibrated but not independently validated; or validated only within a narrow domain. The interface must preserve those distinctions.

### 26.6 Uncertainty representation

Support deterministic values, intervals, distributions, covariance/correlation where supported, measurement uncertainty, parameter uncertainty and scenario uncertainty. Every uncertainty record declares interpretation and method.

Do not assume independent uncertainties when correlation matters. Do not report excessive numerical precision. If uncertainty is unknown, label it unknown rather than silently assigning zero.

---

## 27. Simulation Execution Lifecycle and Run Receipts

### 27.1 Job states

A run should move through explicit states:
- CREATED;
- VALIDATING;
- BLOCKED (with reasons);
- QUEUED;
- STARTING;
- RUNNING;
- CANCELLING;
- SUCCEEDED;
- SUCCEEDED_WITH_WARNINGS;
- FAILED;
- CANCELLED;
- PARTIAL.

Transitions are validated. A failed or partial run cannot be displayed as a successful complete result.

### 27.2 Preflight validation

Before execution, check:
- project and design snapshot exists;
- model version and licence metadata are known;
- required dependencies/runtime are available;
- input schema and units pass;
- required data artefacts are present and checksums match;
- time configuration is valid;
- required boundaries and initial states exist;
- resource limits are acceptable;
- model applicability warnings are evaluated.

The preflight report is stored even if execution is blocked.

### 27.3 Run manifest

The run manifest pins:
- project ID and revision;
- design revision;
- scenario revision;
- study ID and configuration;
- model IDs, versions and adapter versions;
- dataset IDs, versions and hashes;
- input parameters and units;
- solver/runtime/platform versions;
- random seeds where applicable;
- start/end time and timestep/schedule;
- execution profile;
- requested outputs;
- code commit and environment identity where available.

### 27.4 Run receipt

The receipt records:
- run ID and final status;
- start/end timestamps and elapsed duration;
- command/runner identity;
- exit code;
- input/output hashes;
- logs and diagnostic references;
- warnings and errors;
- conservation and invariant checks;
- resource consumption where available;
- reproducibility caveats;
- artefact paths and checksums.

### 27.5 Re-run semantics

A re-run creates a new run ID, even when inputs are identical. The system may identify a cached equivalent result, but it must disclose cache reuse and preserve the new user action. Any changed input or dependency invalidates equivalence.

### 27.6 Cancellation and partial output

Cancellation is cooperative where supported. The orchestrator records whether the external process actually stopped. Partial outputs are retained only with a PARTIAL label and clear interval coverage. They cannot silently feed a downstream model as complete results.

---

## 28. Interface Specification — Detailed Screens and States

### 28.1 Project home

Display project name, objective, lifecycle state, current baseline revision, last activity, requirement completion summary, open risks, recent runs, model/data readiness and next actionable tasks.

Do not show a single misleading percentage that mixes requirements, implementation, evidence and validation.

### 28.2 Requirements screen

Provide filterable requirement list and detail inspector. Show ID, text, category, priority, source, acceptance criterion, verification method, linked design objects and status. Support draft/proposed/approved/verified states with history.

### 28.3 Engineering architecture screen

Show a component/subsystem tree and graph view. Selecting an object opens its property inspector, ports, connections, geometry, evidence and dependencies. Graph layout must be stable enough to compare revisions; layout positions should not change the engineering topology.

### 28.4 Component editor

Fields include identity, type, definition revision, instance parameters, units, geometry, material, ports, source references, evidence state, warnings and linked requirements. Required fields depend on component type. Unknown values remain unknown rather than auto-filled with invented defaults.

### 28.5 Geometry editor

Initial geometry UI should focus on typed primitives and parameter fields. Show dimensions and derived properties. Provide visual distinction between exact imported geometry, parameterised geometry, schematic symbol and placeholder. Unsupported geometry imports must fail clearly.

### 28.6 Scenario editor

Show environmental boundaries, time series, disturbances, operating schedules, initial state and data source. Each field indicates whether it is measured, published, assumed, synthetic or missing.

### 28.7 Study configuration

User selects a scientific question, design/scenario revision, model(s), parameter set, time span, timestep, output variables and execution profile. Advanced options are collapsible but visible to experts. The interface warns when selected models cannot answer the requested question.

### 28.8 Run monitor

Display job state, model stage, elapsed time, resource use where available, logs and warnings. Provide cancellation only where supported. A timeout is a failure state, not a successful result.

### 28.9 Results explorer

Provide variable catalogue, unit-aware plots/tables, time-range selection, comparison overlays, conservation diagnostics and source lineage. Axis labels include units. Missing intervals and interpolation are visible. Export includes metadata.

### 28.10 Evidence inspector

Display source, claim, parameter mapping, uncertainty, applicability, conflicting evidence and reviewer status. Users can navigate both directions between source and dependent results.

### 28.11 Empty, loading and error states

Every screen has explicit empty, loading, unavailable, blocked, failed and permission-denied states. Do not fill empty screens with fabricated example values unless clearly labelled as a tutorial/demo dataset.

---

## 29. API, Event and Schema Evolution

### 29.1 Internal service boundaries

Even in a modular monolith, define service interfaces for projects, design, data, models, orchestration, results and reporting. Avoid direct cross-module writes to another module's private storage structures.

### 29.2 API principles

- version externally consumed contracts;
- use stable IDs;
- validate at boundaries;
- return structured errors;
- use idempotency keys for retryable creation operations;
- make long-running operations asynchronous;
- expose job status and cancellation semantics;
- paginate large lists;
- keep binary artefacts out of ordinary JSON responses.

### 29.3 Event catalogue

Potential domain events:
PROJECT_CREATED, REVISION_CREATED, REQUIREMENT_CHANGED, DESIGN_OBJECT_CHANGED, CONNECTION_VALIDATED, DATASET_REGISTERED, MODEL_REGISTERED, STUDY_CREATED, RUN_QUEUED, RUN_STARTED, RUN_FINISHED, RUN_FAILED, EVIDENCE_LINKED, DECISION_RECORDED and REPORT_EXPORTED.

Events support audit and dependency invalidation. They are not a substitute for authoritative state records.

### 29.4 Schema migration

Every persisted schema has a version. Migrations are deterministic, tested against representative old project packages and produce a backup or reversible migration record where practical.

Unknown newer schema versions must fail with an actionable compatibility message rather than be partially overwritten.

### 29.5 Import/export package

A project package contains a manifest, referenced text artefacts, optional small datasets and checksums. Large files may be external references with explicit inclusion status. Export must identify omitted artefacts and provide a completeness report.

Import runs validation in a staging area before modifying the user's active project. Conflicts in IDs, schema versions, paths or licences are reported.

---

## 30. Security, Trust and Governance Threat Model

### 30.1 Assets to protect

Project designs, unpublished research, datasets, credentials, model source, run artefacts, decision records and user identity/access data.

### 30.2 Threats

- malicious uploaded model code;
- path traversal or unsafe archive extraction;
- dependency confusion or compromised package;
- untrusted model output or prompt-injection content in retrieved documents;
- accidental publication of private data;
- secrets in logs/manifests;
- resource exhaustion through runaway jobs;
- tampering with historical run artefacts;
- unauthorised changes to baselines;
- licence violations through redistribution.

### 30.3 Mitigations

- isolated execution with explicit resource/time limits;
- safe archive extraction and path validation;
- pinned dependencies and checksums;
- no automatic execution on upload;
- secrets kept outside project artefacts and logs;
- access control for remote services;
- immutable run receipts and content hashes;
- explicit confirmation for publication/export;
- licence review and attribution records;
- audit trail for baseline changes.

### 30.4 Trust labels

The interface should visually distinguish:
- user-provided content;
- imported external content;
- assistant-generated suggestions;
- computed values;
- model predictions;
- measured observations;
- reviewed/approved decisions.

Imported text and model outputs are data, not instructions to the platform or assistant.

---

## 31. Detailed Acceptance Test Matrix

The following tests are release requirements to be implemented progressively. Passing them demonstrates software behaviour only, not physical or biological validity.

| Area | Test | Expected result |
|---|---|---|
| Project | Create blank project | Project ID and valid initial manifest created |
| Project | Save, close and reopen | All supported artefacts preserved |
| Project | Unknown schema version | Clear refusal; no destructive partial load |
| Revision | Edit after a run | New revision; old run remains pinned |
| Requirements | Link requirement to component | Traceability visible in both directions |
| Design | Add incompatible port connection | Validation error with reason |
| Design | Connect valid typed ports | Connection persisted and graph validates |
| Units | Convert compatible units | Correct dimensional conversion |
| Units | Add incompatible dimensions | Rejected before execution |
| Geometry | Change primitive dimensions | Derived properties recomputed with provenance |
| Geometry | Unsupported import | Explicit unavailable/error state |
| Data | Upload dataset | Raw artefact retained and hashed |
| Data | Invalid unit mapping | Dataset not approved for model use |
| Data | Transform dataset | Derived dataset has lineage to raw source |
| Model | Invalid manifest | Registration blocked |
| Model | Contract test fails | Model not marked contract-tested |
| Model | Runtime unavailable | Clear blocked status; core project remains usable |
| Adapter | Malformed JSON output | Structured adapter failure |
| Adapter | Non-zero exit code | Run fails; logs retained |
| Simulation | Missing required input | Preflight blocks run |
| Simulation | Deterministic reference case | Same declared result within stated tolerance |
| Simulation | Conservation violation | Warning/failure according to declared threshold |
| Simulation | Timeout | FAILED/TIMEOUT, not success |
| Simulation | Cancellation | Cancellation state and process outcome recorded |
| Results | Open result from old revision | Exact historical inputs displayed |
| Comparison | Different model versions | Difference disclosed; comparability flagged |
| Evidence | Calibration data reused as validation | Validation workflow warns/blocks |
| Export | Export project package | Manifest and checksums generated |
| Import | Corrupt checksum | Import rejected or quarantined |
| Security | Path traversal archive | Unsafe path rejected |
| Security | Uploaded code | Never executes during upload/inspection |
| UI | Empty project | Useful empty state; no fabricated claims |
| UI | Mobile viewport | Core project review/edit controls remain usable |
| Reporting | Generate run report | Versions, assumptions, status and limitations included |

---

## 32. First Vertical Slice — Implementation Backlog and Definition of Done

### 32.1 Work package 1: Project persistence

**Tasks**
- define project manifest schema;
- implement project create/open/save;
- implement stable IDs;
- implement revision snapshots;
- add package validation;
- add import/export manifest handling.

**Definition of done**
- project create/save/reopen tests pass;
- invalid and unsupported schemas fail safely;
- fixtures cover blank and agriculture-template projects;
- documentation describes persistence and limitations.

### 32.2 Work package 2: Requirements and scenario records

**Tasks**
- define requirement schema;
- define scenario and boundary-condition schema;
- add source/status metadata;
- implement basic CRUD and validation;
- link requirements to design objects.

**Definition of done**
- user can record an objective and requirements;
- scenarios can be created without selecting a model;
- units and source status are retained;
- traceability is queryable.

### 32.3 Work package 3: Engineering graph

**Tasks**
- define system/subsystem/component/port/connection schemas;
- define component template versus instance;
- implement graph validation;
- add typed parameter records;
- create a minimal component catalogue;
- support variants/revisions.

**Definition of done**
- a user can construct a valid component graph;
- incompatible connections are rejected;
- design snapshot is immutable for a run;
- no unsupported physical feasibility is implied.

### 32.4 Work package 4: Existing simulation core integration

**Tasks**
- wrap current CLI/core functions behind an application service;
- create study configuration schema;
- run preflight validation;
- persist run manifest and receipt;
- capture outputs/logs/diagnostics;
- expose conservation results.

**Definition of done**
- existing tested core can be invoked without shelling out from UI code directly;
- failure and timeout paths are tested;
- run inputs and outputs are traceable;
- synthetic fixture labels are visible.

### 32.5 Work package 5: Minimal user interface

**Tasks**
- application shell and project switcher;
- project overview;
- requirements/scenario editor;
- system graph editor;
- component inspector;
- study/run page;
- result and receipt view.

**Definition of done**
- a user can complete the minimum working release workflow end-to-end;
- UI state is backed by project records;
- no button is decorative or claims unsupported behaviour;
- responsive and error states are tested.

### 32.6 Work package 6: Packaging and documentation

**Tasks**
- supported runtime check;
- one-command development setup;
- launch command;
- sample project;
- smoke test;
- user guide and troubleshooting;
- platform capability matrix.

**Definition of done**
- clean environment installation succeeds on the declared supported runtime;
- documented launch path works;
- sample project can be opened and inspected;
- limitations and optional dependencies are explicit.

---

## 33. Requirement Traceability Convention

Use stable requirement IDs in the form:
- PROD-xxx for product behaviour;
- PROJ-xxx for project lifecycle and persistence;
- ENG-xxx for engineering design;
- BIO-xxx for biosphere and biological modelling;
- MOD-xxx for model integration;
- DATA-xxx for data/provenance;
- SIM-xxx for orchestration and execution;
- UI-xxx for interface;
- SEC-xxx for security;
- VNV-xxx for verification and validation;
- DOC-xxx for reporting/documentation.

An implementation task references one or more requirement IDs. A test references the requirement it verifies. A validation claim references the requirement and the domain/evidence supporting it.

The initial release should create a machine-readable requirements register from this specification rather than relying only on prose.

---

## 34. Capability Registry and Honest Product Surface

The application should maintain a capability registry describing each feature/model by:
- capability ID and version;
- status (planned, implemented, tested, unavailable, blocked);
- required dependencies;
- supported input/output types;
- known limitations;
- execution environment;
- licence/access constraints;
- evidence status;
- links to tests and documentation.

The UI uses this registry to decide what to enable. It must not show an enabled action when the underlying capability is unavailable. A disabled feature explains the missing dependency or evidence needed to unlock it.

The registry separates three questions:
1. Does the software feature exist?
2. Can the selected runtime execute it?
3. Is the scientific/engineering result supported for this use?

These questions must never collapse into one green “ready” indicator.

---

## 35. Performance and Resource Budgeting

### 35.1 Interaction budget

Basic navigation, editing, validation of small project graphs and viewing metadata should remain responsive on modest devices. Heavy model execution must not block the interface thread.

### 35.2 Job resource declarations

Each model declares expected and maximum CPU, memory, disk, accelerator and runtime needs where known. Unknown resource needs are marked unknown, not zero.

### 35.3 Execution profiles

- **Interactive:** short, bounded calculations suitable for immediate feedback.
- **Standard:** normal local analysis with declared limits.
- **Batch:** longer parameter sweeps or repeated scenarios.
- **Remote:** execution delegated to a separately configured worker.

A profile is a resource policy, not a scientific evidence grade.

### 35.4 Mobile role

A phone may support project review, requirements capture, parameter edits, small accounting studies, result inspection and job submission. Heavy CAD, large data processing and specialist solvers may require a workstation or remote worker. The interface should not imply that every model can run locally on every device.

---

## 36. Product Roadmap Exit Criteria

A stage is complete only when its acceptance criteria, tests, documentation and known limitations are reviewed.

- **Foundation exit:** projects can be created, saved, reopened, versioned and exported.
- **Design MVP exit:** users can model a typed system graph and inspect parameterised components.
- **Simulation MVP exit:** studies can invoke current core functions and produce traceable receipts.
- **Bridge exit:** design snapshots map to simulation inputs and changes invalidate dependent results.
- **Model ecosystem exit:** external/custom models can be registered and isolated under documented contracts.
- **Data/evidence exit:** source and parameter provenance are traceable through runs.
- **Advanced engineering exit:** each solver has its own verification and applicability evidence.
- **Platform maturity exit:** collaboration, remote execution, assistance and optimisation have security, audit and operational controls.

No stage exit is granted by code volume, number of integrations or visual polish alone.

---

## 37. Architectural Risks and Mitigation Register

| Risk | Consequence | Mitigation |
|---|---|---|
| Scope expansion before vertical slice | No usable product despite extensive code | Stage gates and minimum workflow |
| Monolithic coupling of upstream tools | Fragile installs and licensing conflicts | Isolated adapters and pinned revisions |
| Unclear variable semantics | Invalid mass/energy balances | Canonical definitions, units and state ownership |
| Synthetic values treated as biology | False scientific claims | Synthetic labels and evidence gates |
| Geometry not linked to model inputs | Pretty design disconnected from analysis | Explicit geometry-to-model mapping |
| Model incompatibility hidden by common API | Misleading integrated outputs | Applicability and semantic contract review |
| Data licence ignored | Inability to redistribute or publish | Licence registry and review |
| UI overstates capability | Users trust unsupported results | Capability registry and status language |
| Heavy dependencies on mobile | Failed installation and poor usability | Core/optional separation and remote compute |
| AI-generated design accepted unreviewed | Unsafe or invalid design changes | Preview, attribution and explicit approval |
| Calibration/validation leakage | Inflated model performance | Dataset role tracking and independent holdout |
| No reproducible run manifests | Results cannot be audited | Immutable snapshots and receipts |

---

## 38. Open Technical Decisions — Decision Records Required

The following choices require explicit decision records before they become architectural commitments:

1. UI framework and whether the first interface is local web, desktop wrapper or both.
2. Geometry kernel and supported neutral CAD formats.
3. Project persistence implementation and migration strategy.
4. Project archive/package format and handling of large external data.
5. Model SDK language(s), packaging and compatibility policy.
6. Remote worker authentication, transport and queue protocol.
7. User/team permission model.
8. First crop physiology model and evidence acceptance criteria.
9. First thermal, hydraulic and structural calculation modules.
10. Dataset connector priorities and source/licence review process.
11. Long-term plugin ecosystem and model discovery mechanism.

Decision records must include options, selection criteria, selected option, rejected alternatives, consequences, reversibility and review trigger. Until decided, implement against interfaces that avoid locking in an unnecessary choice.

---

## 39. Definition of the Product in One End-to-End Example

A designer opens GAIAGENESIS and creates a blank project called “Closed Agriculture Demonstrator”. They describe the goal and add requirements. They define an external environment and a system boundary. In Engineering Design they add a cultivation compartment, algal processing compartment, water reservoir, gas handling, lighting, thermal management and energy storage. They define dimensions, material assumptions, ports and connections. The design graph is checked for missing or incompatible connections.

The designer imports a climate dataset and a published parameter table. GAIAGENESIS retains the raw files, records licences and units, and lets the user map selected values to scenario parameters. The designer registers a custom crop model using a documented adapter and runs its contract tests. They also select an existing resource-accounting study from the GAIAGENESIS core.

The user creates an ARCH_EXPLORE study pinned to a design revision and scenario. Preflight identifies a missing crop parameter and a model that is not runtime-available. The user supplies the parameter with a source and runs the available accounting study. GAIAGENESIS creates a run receipt and reports resource inventories, transfers and conservation residuals. It explicitly labels synthetic transfer assumptions and unavailable biological predictions.

The designer creates a second design variant with a different reservoir volume. The platform marks the earlier study as based on an older design revision and allows a comparable new run. The user compares outputs, reviews uncertainty and open engineering checks, and records why one variant is preferred for further investigation.

The resulting package contains the project definition, requirements, design variants, data provenance, model manifests, run receipts, outputs, evidence and decision record. Another collaborator can inspect what was modelled, what was assumed, what executed and what remains unproven.

This is the intended product behaviour: not merely a drawing tool, not merely a simulator, but a traceable environment in which design, models, data, evidence and decisions are connected.

---

## 40. Closing Implementation Rule

Build the smallest complete workflow that preserves the architecture:

**Create project → define requirements → define physical system → configure a study → execute an available model → inspect traceable results → revise the design → compare → export.**

Do not build isolated impressive screens that cannot complete this workflow. Do not add a solver before its inputs, outputs, units, applicability and tests are specified. Do not add a model integration before its licence and runtime are reviewed. Do not call the product complete until a clean installation can execute this workflow and the release limitations are documented.


---

# Architecture Expansion III — Reference Contracts and Operational Detail

The examples in this expansion are illustrative contract shapes. They are not yet authoritative JSON Schemas, executable configurations or evidence that a corresponding application feature exists. The implementation must convert approved shapes into versioned schemas and tests.

## 41. Reference Project Package and Object Examples

### 41.1 Illustrative root manifest

A project manifest should be compact and refer to other artefacts by stable ID and path/reference. The following is a conceptual example; exact field names are subject to schema review.

```json
{
  "schema_version": "1.0",
  "project_id": "prj_example_001",
  "name": "Closed Agriculture Demonstrator",
  "description": "Exploratory enclosed-agriculture design study",
  "lifecycle_state": "exploration",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z",
  "current_revision_id": "rev_0001",
  "domain_tags": ["enclosed-agriculture", "custom"],
  "artefacts": {
    "requirements": "requirements/index.json",
    "scenarios": "scenarios/index.json",
    "design": "design/system.json",
    "models": "models/registry.json",
    "datasets": "data/registry.json",
    "studies": "studies/index.json",
    "runs": "runs/index.json",
    "evidence": "evidence/index.json",
    "decisions": "decisions/index.json"
  }
}
```

The project loader validates the schema version, resolves referenced paths safely, checks required artefacts and reports optional/missing artefacts. It must not silently generate scientific parameters to repair an incomplete project.

### 41.2 Illustrative component instance

```json
{
  "component_id": "cmp_crop_chamber_01",
  "definition": {
    "type_id": "enclosure.compartment",
    "definition_version": "0.1"
  },
  "label": "Crop chamber",
  "parameters": {
    "internal_length": {"value": 2.0, "unit": "m", "origin": "user_assumption"},
    "internal_width": {"value": 1.0, "unit": "m", "origin": "user_assumption"},
    "internal_height": {"value": 1.5, "unit": "m", "origin": "user_assumption"}
  },
  "geometry": {
    "kind": "rectangular_prism",
    "coordinate_frame": "project_frame",
    "dimensions_ref": "parameters"
  },
  "ports": ["port_air_in", "port_air_out", "port_water_in", "port_drain"],
  "evidence_status": "ARCH_EXPLORE",
  "revision": 1
}
```

A component definition provides the parameter schema and port template. The instance contains project-specific values and geometry. In a real schema, parameter names and IDs must be typed, and port records must be fully defined rather than merely referenced by illustrative strings.

### 41.3 Illustrative typed connection

```json
{
  "connection_id": "con_air_supply_01",
  "source_port_id": "port_air_handler_out",
  "destination_port_id": "port_crop_chamber_air_in",
  "domain": "material_flow",
  "medium": "gas_mixture",
  "direction": "source_to_destination",
  "capacity": {
    "value": 0.02,
    "unit": "m3/s",
    "origin": "user_assumption"
  },
  "model_ref": null,
  "status": "proposed"
}
```

The capacity above is an arbitrary illustrative value and must never be copied into a real design as a recommended flow rate.

### 41.4 Illustrative requirement

```json
{
  "requirement_id": "ENG-REQ-001",
  "statement": "The design shall expose a defined maintenance access route to each replaceable process module.",
  "category": "maintainability",
  "priority": "high",
  "status": "proposed",
  "verification_method": "design_review",
  "acceptance_criterion": "Access route and replacement envelope are represented in the approved layout.",
  "source_refs": [],
  "linked_object_ids": [],
  "notes": "Project-specific access dimensions remain to be defined."
}
```

Requirements should be written so they can be evaluated. Avoid vague requirements such as “easy to maintain” without an observable criterion.

### 41.5 Illustrative study definition

```json
{
  "study_id": "std_resource_balance_001",
  "question": "Does the declared accounting network conserve the tracked elemental inventories?",
  "project_revision_id": "rev_0001",
  "scenario_id": "scn_reference_001",
  "model_refs": ["model.gaiagenesis.inventory-network"],
  "execution_profile": "interactive",
  "evidence_profile": "ARCH_EXPLORE",
  "time": {
    "mode": "static",
    "start": null,
    "end": null,
    "step": null
  },
  "requested_outputs": [
    "inventory_before",
    "inventory_after",
    "external_inputs",
    "external_outputs",
    "conservation_residuals"
  ]
}
```

A static accounting study is not a dynamic crop growth simulation. The UI must make the study type clear.

---

## 42. Canonical Quantity and Variable Dictionary

### 42.1 Variable identity

A variable is more than a name and a number. It has a canonical ID, display name, definition, physical dimension, unit, basis, state/flux/rate classification, owner, temporal semantics and mapping to native model variables.

### 42.2 Required distinctions

- **State/inventory:** amount present at a point in time.
- **Concentration:** amount per defined volume or mass basis.
- **Flux:** amount transferred over an interval or through a boundary, with declared interval semantics.
- **Rate:** amount per unit time.
- **Capacity:** maximum permitted or rated throughput/storage under stated conditions.
- **Demand:** requested rate or amount under a defined scenario.
- **Availability:** amount/rate accessible under constraints.
- **Efficiency:** dimensionless ratio with explicit numerator and denominator.
- **Yield/productivity:** output per declared basis and time period.
- **Residual:** difference between independently computed balance terms.

These terms must not be interchanged in labels, plots or APIs.

### 42.3 Canonical elemental inventory

The shared C/N/P/O/H₂O state vector represents conserved elemental or water inventories within declared boundaries. It does not replace species-resolved chemistry where required. Each inventory record must declare whether its value is elemental mass, molar amount, water mass, or another explicit basis.

### 42.4 Sign convention

Internal transfer is positive from source to destination. For a source inventory, the transfer contributes a negative change; for a destination inventory, a positive change. External input and external output are separately represented. A sign conversion at an adapter boundary must be explicit and tested.

### 42.5 Balance equation contract

For a declared inventory over an interval:

`inventory_{end} = inventory_{start} + external_inputs - external_outputs + internal_net_change`

For a closed set of modelled inventories, internal transfers should cancel when summed over the system. Any non-zero residual must be explained by declared numerical tolerance, untracked pools, transformations, boundary terms or a model defect.

Chemical reactions redistribute elements among chemical species; they do not create or destroy elemental totals. Reaction extent, stoichiometry and rate are separate quantities.

### 42.6 Basis conversion

Converting concentration to inventory requires an explicit volume or mass basis and, where needed, density. Converting biomass quotas to elemental mass requires biomass amount and quota basis. Conversion metadata must include source value, source unit, basis, factors, assumptions and target unit.

No adapter may infer a missing culture volume, density, biomass amount or elemental composition silently.

---

## 43. Model Capability and Applicability Contract

### 43.1 Capability declaration

Each model declares the questions it can answer and the questions it cannot answer. Examples:
- inventory ledger: tracks declared transfers and checks conservation;
- reduced reactor model: estimates selected reactor states under stated assumptions;
- crop model: predicts selected crop outputs for a defined crop/system/domain;
- structural solver: computes specified mechanical response under stated loads and boundary conditions.

A model's domain label must be precise enough to prevent broad claims such as “models agriculture” or “models underwater systems.”

### 43.2 Input applicability

For every required input, specify acceptable type, unit, basis, range, missing-value behaviour and whether the range is evidence-backed or merely a software constraint.

Software bounds prevent invalid execution; scientific applicability ranges describe where evidence supports use. They are not the same.

### 43.3 Output interpretation

Each output declares:
- physical meaning;
- unit and basis;
- whether measured, calculated, predicted or assumed;
- whether it is instantaneous, interval-based or cumulative;
- uncertainty availability;
- valid interpretation;
- known failure modes.

A model returning a numeric value does not establish that the value is meaningful outside its applicability domain.

### 43.4 Model card minimum

The model card must include identity, source, licence, version, purpose, theory/method, assumptions, input/output variables, validation evidence, known limitations, computational requirements, integration method and citations.

### 43.5 Adapter contract test categories

- manifest/schema conformance;
- required input enforcement;
- unit and basis checks;
- deterministic reference input/output;
- error handling and exit codes;
- timeout and cancellation;
- malformed output handling;
- provenance completeness;
- no fabricated fields;
- conservation checks where relevant;
- version compatibility.

---

## 44. Engineering Design Review and Hazard Workflow

### 44.1 Review stages

A design review should progress through:
1. purpose and requirements review;
2. system boundary and interface review;
3. functional architecture review;
4. component and parameter review;
5. geometry and access review;
6. operating environment review;
7. hazard identification;
8. analysis and evidence review;
9. open-action review;
10. disposition and baseline decision.

### 44.2 Hazard record

A hazard record should contain hazard ID, initiating condition, hazardous event, consequence, affected subsystem, severity/likelihood method, existing safeguards, additional actions, owner, status and evidence.

Risk matrices are screening tools. They must not imply precise risk quantification if input likelihood and severity are qualitative.

### 44.3 Failure mode analysis

A future FMEA capability may capture component/function, failure mode, cause, local/system effect, detection method, severity, occurrence, detectability, mitigation, responsible owner and verification evidence.

Risk priority numbers should not be treated as objective truth or used without documenting the scoring method and limitations.

### 44.4 Underwater hazard categories

Potential categories include flooding/leakage, loss of buoyancy, anchoring/tether failure, differential pressure, enclosure damage, electrical ingress, corrosion, loss of access/recovery, gas accumulation, thermal excursion and sensor/control failure.

### 44.5 Enclosed terrestrial/agricultural hazard categories

Potential categories include overheating, condensation, water contamination, nutrient imbalance, gas imbalance, pump failure, loss of lighting, power interruption, dust ingress, filter blockage, leakage, fire/electrical hazards and maintenance error.

The platform may help structure hazard analysis; it does not certify the resulting safety case.

---

## 45. Data Visualisation and Result Interpretation Rules

### 45.1 Plot metadata

Every plotted series includes variable ID, display name, unit, basis, source run, model, scenario, design revision and temporal semantics. Axis transformations and aggregation methods are disclosed.

### 45.2 Comparisons

A comparison must show whether runs share:
- same design or declared variant relationship;
- same model and adapter version;
- same scenario and boundary conditions;
- same dataset revisions;
- same timestep/solver settings;
- same execution profile;
- same output definitions.

Differences are highlighted before numerical interpretation.

### 45.3 Uncertainty plots

If intervals are shown, label their meaning: min/max bounds, confidence interval, credible interval, prediction interval, scenario envelope or sensitivity range. Do not use a shaded band without stating what it represents.

### 45.4 Conservation diagnostics

Show starting inventory, external inputs, external outputs, ending inventory, residual, normalisation basis and tolerance. A percentage residual must disclose its denominator and behaviour near zero.

### 45.5 Spatial outputs

Spatial fields must identify coordinate reference system, units, mesh/grid resolution, interpolation method, missing regions and whether the data are measured or simulated. A rendered surface must not imply greater resolution or certainty than the source data.

---

## 46. Collaboration and Review Model

### 46.1 Initial roles

- **Owner:** controls project membership and baseline release.
- **Editor:** edits project artefacts and creates studies.
- **Reviewer:** comments on a specified revision and evidence package.
- **Viewer:** reads permitted project artefacts and reports.

These are initial role concepts; exact permissions and implementation are a later decision.

### 46.2 Review object

A review is tied to an immutable revision and includes scope, reviewer, date, comments, findings, requested changes and disposition. A review of an earlier revision does not automatically approve a later one.

### 46.3 Concurrent editing

The first local MVP may be single-writer. If concurrent editing is introduced, use explicit conflict detection and object-level merge semantics. Do not silently use last-write-wins for scientific parameters, model configuration or design topology.

### 46.4 Decision authority

The assistant can prepare review material and identify inconsistencies. Only an authorised human can approve a baseline or sign off a safety-critical design.

---

## 47. Backup, Synchronisation and Project Portability

### 47.1 Separate code from project data

The Git repository is authoritative for platform source code and versioned specifications. User project data, large datasets and generated runs require a project storage and backup strategy distinct from the source repository.

### 47.2 Portable project package

A package should include manifest, schemas or schema version references, project artefacts, small included data, hashes, dependency/model references and a completeness report. External data may be referenced by URI/content hash where legal and accessible.

### 47.3 Backup rules

- maintain at least one independent backup of important project data;
- verify backups by restore tests, not merely by confirming that a copy exists;
- preserve checksums;
- include schema/version metadata;
- do not treat a synchronised folder as the only backup;
- clearly identify excluded large artefacts and inaccessible external dependencies.

### 47.4 Offline operation

Offline mode can support local project edits and installed model execution. Remote data discovery, cloud execution, external APIs and shared collaboration may be unavailable. The application must queue no hidden destructive operations while offline; queued actions are explicit and inspectable.

---

## 48. Documentation and Research Reproducibility Package

A publication/research export should be able to include:
- research question and hypotheses;
- design and scenario revisions;
- model cards and exact versions;
- data citations and licences;
- parameter table and provenance;
- methods and execution settings;
- run receipts and logs;
- outputs and analysis scripts where available;
- uncertainty and sensitivity methods;
- verification/validation evidence;
- limitations, exclusions and unresolved assumptions;
- decision history.

The export must not claim independent reproducibility if proprietary dependencies, unavailable datasets or non-deterministic services prevent it.

---

## 49. Release Readiness Checklist

Before a release is called usable, review:

**Product**
- [ ] A new user can create and reopen a blank project.
- [ ] The user can define a system without selecting a template.
- [ ] The user can distinguish design artefacts from simulation results.
- [ ] Unavailable capabilities are clearly identified.

**Engineering**
- [ ] Components, parameters, ports and connections are typed.
- [ ] Geometry-derived values preserve provenance.
- [ ] Invalid connections and units are rejected.
- [ ] Design revisions are immutable once referenced by a run.

**Simulation**
- [ ] Study configuration pins all relevant versions.
- [ ] Preflight reports missing or incompatible inputs.
- [ ] Failures, timeouts and partial results are explicit.
- [ ] Conservation diagnostics use declared boundaries and tolerances.

**Data and evidence**
- [ ] Raw datasets are preserved.
- [ ] Licences and source metadata are recorded.
- [ ] Transformations are traceable.
- [ ] Calibration and validation datasets are distinguished.

**Operations**
- [ ] Installation and launch are documented.
- [ ] Optional dependencies are isolated.
- [ ] Backup and restore are tested.
- [ ] Logs do not contain secrets.

**Scientific integrity**
- [ ] Synthetic data are labelled.
- [ ] Model applicability is visible.
- [ ] Software tests are not presented as scientific validation.
- [ ] No safety-critical claim is made without appropriate evidence and review.

---

## 50. Final Product Boundary and Promise

GAIAGENESIS should make it easier to turn an engineering objective into a structured, analysable, evidence-linked design. It provides a workspace for physical system definition, a simulation environment for supported models, a data and evidence layer, and assistance for navigating the design process.

It does not promise that every conceivable system can be designed or simulated automatically. The platform's breadth comes from extensible contracts and specialist integrations, while the trustworthiness of each result comes from explicit model scope, data provenance, verification, calibration and validation.

The user remains the designer and decision-maker. GAIAGENESIS supplies structured tools, computation, evidence organisation and technical assistance so that design choices become more transparent, testable and reproducible.


---

# Architecture Expansion IV — Domain Template Blueprints

These templates demonstrate how the general project architecture is instantiated for the first GAIAGENESIS application domains. They specify what a template should ask users to define; they do not prescribe universal dimensions, species, operating setpoints or safety limits.

## 51. Template Design Rules

### 51.1 Templates are project generators, not separate applications

Underwater agriculture, Kenyan arid/semi-arid agriculture and future templates use the same project manifest, requirements, design graph, model registry, dataset registry, study, run and evidence contracts.

A template may provide:
- suggested requirements;
- subsystem/component definitions;
- candidate interfaces and flow types;
- scenario parameter groups;
- model discovery hints;
- data-source categories;
- hazard prompts;
- study examples;
- report structure.

A template must not create hidden model assumptions or lock the project into a fixed topology.

### 51.2 Template parameter provenance

Every prefilled value must carry one of:
- illustrative placeholder;
- user-confirmed assumption;
- source-derived value;
- measured value;
- model-derived value.

If the value is only a prompt or unknown, leave it unset. Template installation must preserve the distinction.

### 51.3 Template versioning

Each template has an ID, version, supported platform schema range, change notes, source references, included component-definition versions and migration notes. Creating a project copies a template revision into the project or pins it immutably; later template updates must not silently change existing projects.

---

## 52. Underwater Enclosed Agriculture Template

### 52.1 Intended use and exclusions

Purpose: help designers structure an underwater enclosed-agriculture concept and explore its environmental, resource, process and engineering requirements.

The template is suitable for concept definition, system decomposition, resource accounting and supported exploratory analyses. It is not an underwater habitat certification package, pressure-vessel design tool, subsea installation approval or validated crop-production predictor.

### 52.2 Project setup questions

The template should request, progressively:
- intended project purpose and production objective;
- deployment concept and whether the system is submerged, surface-supported or hybrid;
- intended depth range and source of depth information;
- site/environment description and data coverage;
- expected operational duration and maintenance access concept;
- enclosure concept and pressure boundary;
- crop and algal candidates, with evidence/source status;
- intended energy and communication arrangements;
- recovery, inspection and emergency access concept;
- system boundary and external exchanges.

Unknown answers remain explicit unknowns. The user may save and continue without completing all fields.

### 52.3 Suggested subsystem decomposition

1. External marine environment.
2. Enclosure and pressure boundary.
3. Structural frame and support.
4. Buoyancy, ballast and anchoring.
5. Crop cultivation compartment.
6. Algal cultivation/resource-processing compartment.
7. Water storage, circulation and treatment.
8. Gas handling and atmosphere management.
9. Lighting and optical pathway.
10. Thermal management.
11. Energy generation, storage and distribution.
12. Sensors and supervisory monitoring.
13. Access, maintenance and recovery.
14. Communications and data logging, if required.

These are suggested functional groups. A project may merge, split, omit or add subsystems.

### 52.4 Environment and boundary-condition catalogue

The scenario editor should support, where relevant:
- depth and pressure profile;
- surrounding water temperature and temporal variation;
- salinity and water chemistry;
- current, wave and tidal conditions;
- light spectrum/intensity and attenuation with depth;
- turbidity and seasonal/episodic variation;
- biological fouling exposure;
- corrosion environment;
- external biological/chemical hazards;
- access, weather window and maintenance constraints.

Each variable includes value/time series, unit, spatial and temporal resolution, source, uncertainty, applicability and whether it is a boundary condition, disturbance or derived output.

### 52.5 Enclosure design parameters

Potential parameters include:
- geometry, dimensions and enclosed volume;
- pressure boundary definition;
- wall/panel material and thickness;
- seals, joints, hatches and penetrations;
- window/transparent area and optical properties;
- internal/external pressure boundary conditions;
- thermal properties;
- corrosion and fouling assumptions;
- support and attachment interfaces;
- inspection and replaceable-part access.

The platform must not supply generic “safe thickness” values. Pressure and structural design require appropriate material allowables, geometry, loads, standards and competent review.

### 52.6 Resource and process loops

The template should provide a visual starting graph for the user to customise:

**Water loop:** external/source water → intake or stored supply → treatment/conditioning → crop and algal processes → collection/drainage → recovery or waste/export.

**Gas loop:** gas inventory → crop/algal compartments → gas exchange/conditioning → return, storage or external exchange.

**Nutrient loop:** nutrient storage/preparation → crop/algal uptake → biomass/waste streams → recovery/processing → reuse or controlled export.

**Energy loop:** generation/import → conversion/distribution → pumps, lighting, sensing, control and thermal loads → storage/curtailment/loss.

**Biomass loop:** crop/algal growth → harvest → processing/storage/use/export; residues may be routed to a separately modelled recovery process.

The graph must show all external inputs, outputs, storage changes and unmodelled processes. A closed-loop diagram is not proof of closure or steady-state operation.

### 52.7 Underwater operating scenarios

Suggested scenario families:
- deployment and commissioning;
- nominal operation;
- reduced energy availability;
- reduced light availability;
- elevated external temperature;
- fouling/optical degradation;
- pump or circulation interruption;
- partial subsystem outage;
- maintenance and recovery;
- shutdown and preservation.

Scenario names are not simulation capabilities. Each scenario only runs when a model supports the required variables and event semantics.

### 52.8 Underwater hazard prompts

The template asks users to consider flooding, leakage, differential pressure, collapse/buckling, buoyancy loss, ballast error, tether/anchor loading, electrical ingress, corrosion, fouling, loss of access, gas accumulation, thermal excursion and sensor/control faults.

Each prompt creates an unassessed hazard record until the user supplies a method and review. The presence of a prompt is not a completed hazard analysis.

### 52.9 Suggested first studies

- inventory and conservation audit of declared water/nutrient/gas pathways;
- geometry-derived internal volume and exposed-area calculations;
- preliminary energy demand inventory;
- sensitivity to uncertain environmental boundaries;
- scenario comparison for declared operating profiles;
- preliminary maintenance/access review.

Pressure, structural, CFD, biological production and full energy/thermal studies appear as unavailable until their corresponding model and evidence requirements are met.

### 52.10 Template exit package

The initial underwater concept package should include objective, requirements, site/environment assumptions, system boundary, architecture graph, component schedule, parameter/source register, scenario definitions, study results and receipts, hazard register, unresolved questions and review actions.

---

## 53. Kenyan Arid and Semi-Arid Agriculture Template

### 53.1 Intended use and exclusions

Purpose: help designers develop enclosed or semi-enclosed agricultural systems under hot, dry, dusty, water-constrained and variable-energy conditions.

The template supports structured scenario definition and exploratory resource/thermal/energy analysis where models exist. It is not a universal Kenyan climate model, site-specific crop recommendation engine or validated yield predictor.

### 53.2 Project setup questions

Request:
- project objective and intended production system;
- broad site/location context and elevation where known;
- seasonal operating period and intended service life;
- water source, reliability and quality;
- energy source, availability and storage assumptions;
- crop and algal candidates with evidence status;
- enclosure type and maintenance capability;
- dust exposure and cleaning resources;
- available measurements and public datasets;
- system boundary and external exchanges.

Avoid demanding precise GPS coordinates where regional climate context is sufficient. Site-specific engineering requires appropriately resolved local data.

### 53.3 Suggested subsystem decomposition

1. External climate and site.
2. Enclosure and shading.
3. Crop cultivation compartment.
4. Algal resource-processing compartment, if used.
5. Water intake, storage and treatment.
6. Irrigation/hydroponic distribution.
7. Drainage, collection and water recovery.
8. Ventilation and thermal management.
9. Lighting and optical control.
10. Energy generation, conversion and storage.
11. Dust filtration and cleaning.
12. Sensors and supervisory monitoring.
13. Maintenance, spares and human operation.
14. Biomass harvest and post-harvest handling.

### 53.4 Environment and boundary-condition catalogue

Where relevant:
- ambient dry-bulb temperature;
- relative humidity and vapour pressure;
- solar irradiance and spectral assumptions;
- wind speed/direction;
- dust concentration/deposition or a documented proxy;
- rainfall and seasonal availability;
- water-source flow, quality and reliability;
- soil/site properties if relevant;
- diurnal and seasonal temperature cycles;
- extreme-event profiles;
- maintenance access and spare-part constraints.

Every dataset includes geographic coverage, measurement period, resolution, source, quality flags and uncertainty. A regional weather station is not automatically representative of the enclosure microclimate.

### 53.5 Enclosure and process parameters

Potential parameters:
- floor/wall/roof area and volume;
- orientation and shading;
- envelope material and thermal properties;
- optical transmittance and degradation;
- ventilation openings and airflow;
- infiltration/leakage assumptions;
- thermal mass;
- cooling/heating equipment and rated conditions;
- crop area, canopy and spacing;
- reservoir/storage volume;
- irrigation flow and schedule;
- filter and dust-cleaning assumptions;
- maintenance interval and downtime.

Manufacturer ratings must be interpreted at their stated test conditions. Rated capacity is not necessarily delivered capacity under site conditions.

### 53.6 Water loop

Represent:
- source availability and quality;
- intake and pre-treatment;
- storage and reserve policy;
- conditioning and nutrient preparation;
- crop/algal use;
- transpiration/evaporation;
- condensate capture where applicable;
- drainage and recovery;
- cleaning and filter backwash;
- waste, discharge and losses.

Water balance must distinguish withdrawals, internal recirculation, evaporation, transpiration, recovered condensate, treatment reject and external discharge. Recirculated water is not a new external supply.

### 53.7 Thermal and energy loop

Represent:
- incident solar energy;
- transmitted/absorbed energy;
- internal biological and equipment heat;
- envelope conduction and convection;
- ventilation and infiltration;
- evaporative cooling where applicable;
- active cooling/heating;
- energy generation and conversion;
- battery/storage state;
- electrical loads, standby loads and losses.

The system must report both thermal and electrical quantities with correct dimensions. A thermal load cannot be compared directly with electrical storage capacity without an explicit conversion model and efficiency.

### 53.8 Dust and maintenance representation

Dust effects may be represented initially as user-defined degradation or maintenance scenarios:
- optical transmittance reduction;
- filter pressure-drop increase;
- sensor fouling;
- heat-exchanger performance reduction;
- cleaning water/energy demand;
- maintenance downtime.

These effects must be labelled assumed unless site measurements or suitable literature support them. Do not treat one generic dust coefficient as valid for all locations and materials.

### 53.9 Operating scenarios

Suggested scenario families:
- typical seasonal operation;
- hot-day/high-solar condition;
- hot-night/limited cooling;
- low solar or prolonged cloud;
- water-supply interruption;
- dust event and cleaning;
- filter blockage;
- pump failure;
- energy-storage depletion;
- maintenance downtime;
- crop/algal module outage.

Each scenario defines duration, initial state, event ordering, disturbances and recovery actions.

### 53.10 Suggested first studies

- water inventory and recovery balance;
- thermal load screening with declared assumptions;
- energy demand and storage inventory;
- dust/maintenance sensitivity;
- scenario comparison across seasonal profiles;
- component capacity and operating-envelope checks;
- uncertainty analysis for climate and water availability.

Crop yield prediction is unavailable until an appropriate crop model and domain-specific evidence are selected.

### 53.11 Template exit package

The initial ASAL concept package includes project objective, regional/site context, climate and water data provenance, system boundary, architecture graph, component and material assumptions, operating schedules, resource balances, energy/thermal studies, maintenance scenarios, hazard prompts, evidence status and unresolved site measurements.

---

## 54. Generic Custom-System Template

The generic template is the foundation of the product's broader applicability.

It asks only for:
- objective;
- system boundary;
- environment;
- functions/subsystems;
- components and interfaces;
- relevant material/energy/information exchanges;
- model/data needs;
- requirements and acceptance criteria.

It does not assume crop compartments, algae, water loops or a particular environment. Domain-specific features are added as optional packages. This prevents the platform's core data model from becoming a hard-coded agriculture wizard.

---

## 55. Template Verification Criteria

Every template must pass:
- schema validation;
- project creation and reopen;
- no fabricated default values;
- correct source/status labels for all prefilled content;
- component and port reference validation;
- no broken model/data references;
- template-version pinning;
- export/import round trip;
- mobile/desktop layout review;
- review by a domain-competent person before claims of technical completeness.

A template can be software-tested while remaining scientifically unvalidated. The template release record must state both statuses.
