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
