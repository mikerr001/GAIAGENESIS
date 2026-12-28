# GAIAGENESIS — Implementation Blueprint and Contract Catalogue

**Document ID:** GAIAGENESIS-IMPLEMENTATION-BLUEPRINT-001  
**Version:** 0.1  
**Status:** Proposed implementation companion to the Master Product & System Architecture v0.3  
**Parent architecture:** [MASTER_PRODUCT_SYSTEM_ARCHITECTURE_v0.3.md](MASTER_PRODUCT_SYSTEM_ARCHITECTURE_v0.3.md)  
**Scope:** Translate the product architecture into implementable package boundaries, contracts, user stories, engineering workflows and release gates.  
**Important:** This document is a design baseline, not a statement that these modules already exist.

---

## 1. Implementation objective

Deliver GAIAGENESIS as a coherent application in which a user can create a project, define an enclosed agricultural system, configure an available analysis, run it, inspect traceable results and revise the design.

The first implementation is a vertical slice, not an attempt to implement every future solver. It must establish durable interfaces so that advanced CAD, crop models, thermal models, data connectors and remote execution can be added without restructuring the project core.

## 2. Architectural recommendation

### 2.1 Start as a modular monolith

Use one application deployment with clearly separated internal packages. Keep external model processes isolated behind adapters. Avoid microservices until there is a demonstrated scaling, security, deployment or collaboration requirement.

Reasons:
- fewer moving parts for the first usable product;
- simpler local/offline operation;
- easier packaging for the current Python repository;
- clear ownership boundaries without network-service overhead;
- a future path to extract services if justified.

### 2.2 Separate application interface from domain logic

The UI must not directly edit arbitrary files, invoke model subprocesses or implement scientific equations. It calls application services. Application services validate requests, coordinate domain modules and persist records. Domain modules own rules and calculations. Infrastructure handles files, subprocesses, logging and external tools.

### 2.3 Keep scientific core independent

The existing GAIAGENESIS resource accounting, unit, timing, reaction and coupling functionality remains importable without the UI. The UI is a client of the application layer, not a replacement for the CLI or scientific core.

## 3. Proposed package boundaries

The following is a target layout. Reconcile it with the actual repository before creating directories or moving code.

```text
src/gaiagenesis/
  core/                  # Existing scientific and accounting primitives
  projects/              # Project manifests, IDs, revisions, package IO
  requirements/          # Requirement records and traceability
  scenarios/             # Environment, boundaries, operating schedules
  engineering/
    systems/             # System, subsystem, component definitions
    ports/               # Typed interfaces and connection contracts
    geometry/            # Primitive geometry and derived properties
    materials/           # Material records and property provenance
    validation/          # Engineering graph and parameter checks
  biosphere/
    studies/             # Study definitions and input configuration
    variables/           # Canonical variable dictionary and mappings
    coupling/            # Shared state and temporal coupling
  models/
    registry/            # Model manifests, cards and capability records
    adapters/            # Adapter discovery and contract validation
    execution/           # Isolated process/container runners
  data/
    registry/            # Dataset metadata and source records
    ingestion/           # Upload, parsing and validation
    transforms/          # Unit/basis transformations and lineage
    evidence/            # Claims, provenance and applicability
  orchestration/
    jobs/                # Job lifecycle and status transitions
    preflight/           # Run readiness checks
    receipts/            # Immutable run receipts
  analysis/
    comparison/          # Variant and run comparisons
    uncertainty/         # Uncertainty and sensitivity interfaces
  reporting/
    exports/             # Project and study report generation
  application/
    services/            # Use-case orchestration
    dto/                 # Validated request/response objects
  infrastructure/
    storage/             # Filesystem/project package backend
    process/             # Subprocess management
    logging/             # Structured logging
    config/              # Runtime and environment configuration
  cli/                   # Existing CLI entry points
  ui/                    # UI integration only, if co-located
```

A separate frontend may live in an application directory if a dedicated web client is selected. Do not duplicate business rules in frontend code.

## 4. Module dependency rules

Allowed direction:
- UI → application services.
- CLI → application services or domain services.
- Application services → domain modules and ports.
- Domain modules → stable domain abstractions.
- Infrastructure → implements ports defined by application/domain.
- Adapters → model-specific translation at the integration boundary.

Prohibited patterns:
- UI importing private model implementation internals;
- domain calculations depending on UI framework;
- adapters modifying canonical shared state directly;
- one external model importing another external model's private code through GAIAGENESIS;
- project persistence importing arbitrary modules from uploaded model packages;
- scientific equations duplicated in multiple UI components.

## 5. Core application service contracts

The exact language-level signatures may change, but responsibilities must remain stable.

### 5.1 Project service

Operations:
- create_project(metadata);
- open_project(project_id_or_path);
- save_project(project_id);
- list_projects(filters);
- create_revision(project_id, change_summary);
- validate_project(project_id);
- export_project(project_id, destination, include_policy);
- import_project(package, staging_location).

Returns structured objects and diagnostics. It never silently repairs missing scientific values.

### 5.2 Engineering service

Operations:
- add_system(project_id, definition);
- add_component(project_id, component_definition, instance_parameters);
- update_component(project_id, component_id, patch);
- connect_ports(project_id, source_port_id, destination_port_id, connection_definition);
- validate_design(project_id, design_revision_id);
- create_variant(project_id, parent_revision_id, changes);
- derive_geometry_properties(component_id, geometry_definition).

The service validates schema, units, port compatibility and references. It does not claim structural feasibility unless a corresponding analysis module is invoked.

### 5.3 Scenario service

Operations:
- create_scenario(project_id, scenario_definition);
- update_boundary_condition(scenario_id, condition);
- attach_time_series(scenario_id, dataset_id, variable_mapping);
- validate_scenario(scenario_id);
- create_scenario_variant(scenario_id, changes).

### 5.4 Model registry service

Operations:
- register_model(manifest);
- validate_manifest(model_id);
- run_contract_tests(model_id, test_bundle);
- inspect_runtime(model_id, execution_target);
- list_compatible_models(study_requirements);
- get_model_card(model_id, version).

Registration is not the same as approval for a particular scientific use.

### 5.5 Study and orchestration service

Operations:
- create_study(project_id, study_definition);
- preflight_study(study_id);
- submit_run(study_id, execution_profile);
- get_run_status(run_id);
- cancel_run(run_id);
- get_run_receipt(run_id);
- compare_runs(run_ids, comparison_spec).

A run pins all inputs before execution begins.

### 5.6 Data and evidence service

Operations:
- ingest_dataset(file, metadata);
- validate_dataset(dataset_id);
- transform_dataset(dataset_id, transformation_spec);
- register_parameter_source(parameter_id, source_ref);
- create_evidence_claim(claim_definition);
- assess_applicability(model_id, dataset_or_scenario_ref).

## 6. Project persistence contract

### 6.1 Initial backend

A filesystem-backed project store is the preferred first implementation because it supports local/offline operation and is inspectable. It should use safe path resolution, atomic writes where practical, schema validation and content hashes.

### 6.2 Atomic update behaviour

For a project save:
1. validate incoming project state;
2. write updated artefacts to a staging directory;
3. compute hashes;
4. write/verify manifest references;
5. atomically replace or commit the new snapshot;
6. preserve prior immutable revision;
7. return a save receipt.

If any step fails, retain the previous valid state. Never partially overwrite a project and report success.

### 6.3 Concurrency

The first local MVP may enforce one writer per project. If a second writer attempts an update, detect the stale revision and require reload/merge. Do not silently overwrite.

### 6.4 Project paths

All project artefact paths are relative to the project root and must be normalised. Reject absolute paths, parent traversal and symlink escapes when importing untrusted packages.

## 7. Design domain contracts

### 7.1 Component definition

A component definition declares:
- type ID and version;
- human-readable name and description;
- parameter schema;
- ports and allowed media;
- geometry schema;
- default material references, if any;
- model mappings;
- required and optional fields;
- source/licence for manufacturer-derived definitions.

### 7.2 Component instance

An instance references a component definition revision and contains project-specific parameters, geometry, ports, evidence, requirements and state. A missing parameter remains missing unless a documented default is selected and recorded.

### 7.3 Connection validator

Validation phases:
1. referenced ports exist;
2. source/destination direction is compatible;
3. domain and medium are compatible;
4. units and dimensions are compatible;
5. connection cardinality is respected;
6. capacity/operating-range constraints are checked if declared;
7. system boundary treatment is explicit;
8. warnings identify unsupported physical assumptions.

### 7.4 Geometry engine scope

Initial geometry should be intentionally small: rectangular prism, cylinder, sphere, plane and simple extrusion if implementation cost permits. Derived area/volume calculations require unit tests and reference cases. Mesh generation, Boolean solid operations, CAD constraints and finite-element meshing are separate future integrations.

## 8. Biosphere and model execution contracts

### 8.1 Study definition

A study identifies the question, project/design revision, scenario, model set, input parameter set, time semantics, output variables, execution profile and evidence profile.

### 8.2 Preflight result

Preflight returns:
- ready/block status;
- errors;
- warnings;
- missing parameters;
- incompatible units;
- unavailable runtimes;
- unsupported model mappings;
- out-of-domain inputs;
- missing data artefacts;
- expected resource profile where known.

### 8.3 Execution isolation

The process runner must:
- use a controlled working directory;
- pass a versioned request;
- enforce timeout and resource limits where supported;
- capture stdout/stderr and exit code;
- parse output against schema;
- reject malformed or incomplete responses;
- hash request and response;
- record runtime environment;
- prevent untrusted output from being treated as executable content.

### 8.4 Failure semantics

A runner error is a structured result with category, message, model ID/version, request ID, exit code, log reference and retryability where known. Do not swallow exceptions and return empty success-shaped results.

## 9. UI-to-service use-case flow

For the minimum workflow:

1. User creates project in UI.
2. UI sends a validated create request to ProjectService.
3. Service creates manifest and initial revision.
4. User adds system and components.
5. EngineeringService validates and persists design objects.
6. User configures study.
7. StudyService pins design/scenario/model inputs.
8. PreflightService returns blocking errors and warnings.
9. User submits a ready study.
10. Orchestrator creates run ID and immutable run manifest.
11. Process runner invokes the selected core operation or adapter.
12. Result parser validates response and writes output artefacts.
13. Receipt service records execution.
14. Results UI reads result catalogue and diagnostics.
15. User creates a design variant and reruns.

The UI must not skip steps 6–13 by directly invoking a model process.

## 10. First application screen requirements

### 10.1 Project list
- project name and short objective;
- current revision;
- last modified;
- lifecycle state;
- local availability;
- create/open/import actions.

### 10.2 Project overview
- objective;
- requirements summary;
- design maturity;
- scenario coverage;
- model availability;
- recent runs;
- unresolved blockers;
- next actions.

### 10.3 Engineering workspace
- system tree;
- graph/layout canvas;
- component palette;
- selected-object inspector;
- validation panel;
- revision/variant selector.

### 10.4 Simulation workspace
- study list;
- study configuration;
- model and runtime readiness;
- preflight diagnostics;
- run monitor;
- result catalogue.

### 10.5 Evidence workspace
- dataset registry;
- model cards;
- parameter provenance;
- source references;
- claim/evidence status;
- calibration/validation separation.

## 11. Technology selection criteria

Do not select frameworks by popularity alone. Evaluate candidate stacks against:

| Criterion | Required property |
|---|---|
| Python core integration | Can call existing Python package without fragile glue |
| Mobile access | Usable from Android browser or supported app |
| Desktop access | Practical on Windows 10 and modest hardware |
| Offline operation | Core project editing works without network |
| 3D/geometry extension | Can host a future geometry viewer/editor |
| Forms and data tables | Reliable typed editors for parameters and metadata |
| Long-running jobs | UI remains responsive during execution |
| Packaging | Straightforward installation and updates |
| Accessibility | Keyboard, screen reader and contrast support |
| Maintenance | Mature ecosystem and understandable codebase |

A local web application is a strong initial candidate because it can serve a browser UI on the same machine and can be opened from another device on a trusted local network. It is not yet a locked decision. A desktop wrapper may follow if it materially improves file access or packaging.

## 12. User story catalogue

### Project authoring
- As a designer, I can create a blank project so that I am not constrained by a template.
- As a designer, I can record objectives and requirements so that the system has a traceable purpose.
- As a reviewer, I can inspect the exact project revision so that comments apply to a stable artefact.

### Engineering definition
- As a designer, I can add components and typed connections so that the physical architecture is explicit.
- As a designer, I can define dimensions and material assumptions so that geometry and parameters are inspectable.
- As a designer, I can branch a design variant so that alternatives do not overwrite the baseline.

### Simulation
- As a modeller, I can select an available model and see its limitations before running it.
- As a modeller, I can configure time and boundary conditions explicitly.
- As a modeller, I can inspect preflight failures before execution.
- As a researcher, I can reproduce a run from pinned inputs and versions.

### Data and evidence
- As a researcher, I can attach a dataset and record its licence and source.
- As a modeller, I can trace a parameter to the source and transformation that produced it.
- As a reviewer, I can distinguish calibration data from independent validation data.

### Assistance
- As a designer, I can request a draft requirement set from my objective.
- As a modeller, I can ask why a run was blocked and receive references to the missing inputs.
- As a reviewer, I can request a summary of differences between two revisions.
- As an owner, I can review and accept/reject suggested changes before they alter the project.

## 13. First-release non-goals

The first release does not need:
- a general-purpose parametric CAD kernel;
- full 3D editing of arbitrary imported solids;
- CFD, FEA or certified structural calculations;
- a validated crop growth model;
- real-time control of physical systems;
- multi-user collaborative editing;
- public cloud hosting;
- automatic web crawling of scientific literature;
- an autonomous agent that changes engineering designs;
- universal compatibility with every model framework.

The product architecture should make later integration possible without pretending these features exist now.

## 14. Build order and dependency graph

Recommended order:

1. project schema and persistence;
2. revision snapshots and package validation;
3. requirements and scenario records;
4. engineering component/port/connection schema;
5. graph validation and parameter units;
6. study definition and preflight;
7. run manifest, orchestration and receipt;
8. integration with existing core accounting commands;
9. minimum UI for the end-to-end workflow;
10. report/export and sample project;
11. model registry and custom adapter onboarding;
12. dataset ingestion and evidence lineage;
13. geometry viewer and engineering analyses;
14. advanced solvers, calibration and validation.

Do not build the model marketplace, optimisation engine or AI copilot before the end-to-end project workflow works.

## 15. Implementation exit checklist

- [ ] Existing core package remains usable without UI dependencies.
- [ ] Project schema and migrations are versioned.
- [ ] Project create/open/save/export are tested.
- [ ] Design graph and parameter units are validated.
- [ ] Study inputs pin immutable revisions.
- [ ] Preflight blocks incomplete/invalid configurations.
- [ ] Runs have manifests, receipts, logs and checksums.
- [ ] Failure and timeout paths are tested.
- [ ] Results link back to exact source artefacts.
- [ ] UI can complete the minimum end-to-end workflow.
- [ ] Clean installation and documented launch succeed.
- [ ] Capability and evidence limitations are visible.

## 16. Relationship to current repository

The current repository already has a tested scientific/accounting core, schemas, CLI, adapters and upstream integrations with differing levels of runtime/evidence maturity. This blueprint proposes the application and project layer around that core.

Before implementation:
- inspect current package layout and avoid duplicating existing modules;
- preserve working tests and public CLI behaviour;
- use the existing unit registry and canonical resource contracts;
- do not rewrite or merge upstream model sources;
- add project/application modules incrementally;
- run the full test suite after each vertical slice;
- update the README and architecture status when capability changes.

The implementation must use the repository's declared supported Python range. A local runtime outside that range is not made supported by bypassing metadata.

## 17. Change control

Any change to package boundaries, project schema, run manifest or adapter protocol must include:
- rationale and alternatives;
- compatibility impact;
- migration approach;
- tests;
- documentation update;
- explicit statement of whether the change affects existing projects or runs.

The blueprint remains subordinate to the Master Product & System Architecture and the scientific Master Specification. Where they conflict, stop and record a decision rather than choosing silently.
