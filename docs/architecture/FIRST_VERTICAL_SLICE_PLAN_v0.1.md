# GAIAGENESIS First Vertical Slice — Executable Delivery Plan v0.1

**Document ID:** GAIAGENESIS-VERTICAL-SLICE-PLAN-001  
**Status:** Proposed build plan; task completion must be evidenced by commits and tests.  
**Target:** A demonstrable, local-first workflow connecting project creation, engineering definition, a bounded analysis, and traceable results.

## 1. Release objective

Deliver one complete workflow rather than a broad but hollow interface:

1. Create a project from blank or an underwater/ASAL starter.
2. Define a simple enclosed-agriculture system using typed components and connections.
3. Validate project structure and engineering graph.
4. Configure one explicitly supported study.
5. Run an existing GAIAGENESIS-owned deterministic analysis through the application service.
6. Inspect results, diagnostics and immutable run receipt.
7. Create a design variant and compare its result with the baseline.

This is a first product slice, not a general-purpose CAD kernel or validated digital twin.

## 2. Explicit scope

### Included
- Filesystem-backed project package.
- Project schema and migration/version field.
- Requirements and design revision records.
- Small component catalogue: enclosure, crop unit, algal/PBR unit, reservoir, pump, gas exchange, sensor, energy source and generic component.
- Typed ports and connections for material, energy, signal and information domains.
- Basic 2D/parameter-based geometry: rectangular enclosure and cylindrical vessel dimensions with unit-aware derived volume/area where supported.
- Structural/reference validation and connection compatibility checks.
- Scenario record for underwater and Kenya ASAL boundary conditions.
- Study setup and preflight diagnostics.
- One existing, bounded deterministic resource-balance analysis.
- Run manifest, logs, result catalogue and report export.
- Browser-accessible local UI as a candidate implementation, subject to stack decision.

### Excluded
- General-purpose parametric CAD and arbitrary solid modelling.
- CFD, FEA, multiphysics or certified structural design.
- A validated crop physiology model for hydroponic/underwater or Kenyan ASAL production.
- Fully dynamic coupled algae–crop physiology.
- Autonomous control or actuator authority.
- Unrestricted execution of user-uploaded scripts.
- Multi-user live collaboration.
- Claims of operational life-support performance.

## 3. Work packages and exit criteria

### WP0 — Baseline and architecture reconciliation
Tasks:
- Inspect current package, tests, schemas, CLI and adapter contracts.
- Record current branch/head and preserve clean working tree.
- Reconcile proposed project schema with existing scenario and adapter schemas.
- Identify package namespace collisions and migration requirements.

Exit:
- Baseline report committed.
- No existing tests or CLI commands removed.
- Architecture decisions affecting scientific contracts are recorded, not silently assumed.

### WP1 — Project package and persistence
Tasks:
- Implement Project model parsing/validation against project.schema.json.
- Add project create/open/list/save services.
- Add atomic writes and content hashes.
- Implement stable IDs, duplicate detection and reference integrity.
- Add immutable design revision creation.
- Add import path traversal and symlink-escape protection.

Exit:
- Create → save → close → reopen round-trip passes.
- Invalid project is rejected with actionable diagnostics.
- Failed save leaves previous valid package intact.
- Revision hash is deterministic.

### WP2 — Engineering domain
Tasks:
- Implement versioned component definitions and instances.
- Implement typed ports and connection graph.
- Implement unit/dimension and direction compatibility checks.
- Implement first geometry primitives and derived properties.
- Implement requirement allocation and traceability.
- Add design validation report.

Exit:
- User can create enclosure, algal unit, crop unit, reservoir and pump.
- Invalid port direction/domain/medium is blocked.
- Unsupported geometry is explicitly reported, not guessed.
- Requirement-to-component traceability is queryable.

### WP3 — Scenario and study configuration
Tasks:
- Define scenario records and boundary-condition catalogues.
- Provide underwater and ASAL starter profiles with explicit unknowns.
- Define study object with pinned design/scenario/model versions.
- Implement time contract and preflight diagnostics.
- Keep energy as an explicit scenario input/storage parameter, not a global feasibility gate.

Exit:
- A study cannot start with unresolved required parameters.
- Time basis, timestep and event schedule are explicit.
- Starter profiles do not invent missing site measurements.

### WP4 — Analysis integration
Tasks:
- Select one existing GAIAGENESIS-owned analysis suitable for an end-to-end workflow.
- Define the input mapping and output contract.
- Invoke through application/orchestration service, not UI subprocess calls.
- Record model/adapter version and input hashes.
- Audit resource conservation and expose diagnostics.

Exit:
- A deterministic fixture runs end-to-end.
- Invalid input blocks before execution.
- Results are traceable to pinned inputs.
- Output maturity is labelled accurately.

### WP5 — Results and comparison
Tasks:
- Create immutable run receipt.
- Store output metadata, hashes, units and time basis.
- Show key outputs and warnings.
- Compare two runs/design revisions.
- Export a report with assumptions and limitations.

Exit:
- User can compare baseline and variant.
- Historical results remain unchanged after design edits.
- Report clearly distinguishes implemented/tested from calibrated/validated.

### WP6 — User interface
Tasks:
- Project list/create screen.
- Project overview and requirements panel.
- Engineering workspace with system tree, component palette, canvas and inspector.
- Scenario/study configuration panel.
- Preflight and run monitor.
- Results/compare/evidence view.
- Responsive layout for phone and desktop.

Exit:
- Core workflow is operable without editing JSON by hand.
- UI calls application services only.
- Keyboard navigation, labels, error states and narrow-screen layout are tested.

### WP7 — Release hardening
Tasks:
- Full test suite on supported Python versions.
- Build wheel and source distribution.
- Clean installation and CLI smoke.
- Import/export security tests.
- Dependency and licence inventory.
- Document supported platforms and known limitations.

Exit:
- CI green.
- Installation and quick-start instructions verified.
- No unresolved critical security or licence blocker for the chosen distribution mode.
- Capability and evidence status published.

## 4. Recommended build order

1. WP0 baseline and reconciliation.
2. WP1 project package and persistence.
3. WP2 engineering graph and basic geometry.
4. WP3 scenario/study/preflight.
5. WP4 one deterministic analysis integration.
6. WP5 receipts, results and comparison.
7. WP6 UI around the already working service workflow.
8. WP7 release hardening.

Do not start by building a visually impressive 3D canvas. First make the underlying project graph, persistence and validation correct. A UI that edits invalid or untraceable state creates expensive rework.

## 5. Minimum application navigation

- Projects
- Project Overview
- Requirements
- Engineering Design
- Scenarios
- Studies
- Runs & Results
- Data & Evidence
- Model Registry
- Settings

For the first slice, Model Registry and Data & Evidence may be read-only/catalogue views. Do not imply all future model connectors are executable.

## 6. Test matrix

| Area | Required cases |
|---|---|
| Project | valid create, invalid schema, duplicate IDs, unknown extension preservation |
| Persistence | atomic save, interrupted save, stale revision, path traversal, symlink escape |
| Revision | parent link, immutable snapshot, deterministic hash |
| Engineering | valid connection, reversed direction, incompatible medium, unknown port, duplicate connection |
| Geometry | known volume/area fixtures, unit conversion, invalid dimensions |
| Scenario | missing boundary, unknown unit, explicit unknown, time basis |
| Study | unresolved model, missing mapping, unsupported timestep, pinned inputs |
| Execution | success, timeout, nonzero exit, malformed output, invalid units |
| Results | immutable receipt, hash mismatch, stale marker, comparison |
| Evidence | synthetic marker, uncalibrated label, independent validation separation |
| UI | phone width, desktop width, keyboard, accessible labels, blocked state |
| Release | supported Python matrix, wheel install, CLI smoke, licence inventory |

## 7. Definition of done

A vertical slice is done only when a new user can complete the full workflow from the UI and the resulting project can be reopened and audited. A notebook, isolated demo, screenshot, mocked result or manually edited JSON file is not sufficient.

Every delivered capability must have:
- implementation path;
- automated test;
- user-visible state;
- documented limitations;
- evidence status;
- reproducible example or fixture.

## 8. First implementation tickets

| ID | Ticket | Depends on | Acceptance evidence |
|---|---|---|---|
| GS-001 | Add project schema to package | — | Schema tests |
| GS-002 | Project model and validator | GS-001 | Valid/invalid fixtures |
| GS-003 | Project filesystem store | GS-002 | Atomic round-trip tests |
| GS-004 | Revision snapshot/hash service | GS-003 | Determinism tests |
| GS-005 | Component definition registry | GS-002 | Definition validation |
| GS-006 | Port/connection graph validator | GS-005 | Compatibility tests |
| GS-007 | Geometry primitives | GS-005 | Reference geometry tests |
| GS-008 | Scenario/study records | GS-002 | Schema and integrity tests |
| GS-009 | Study preflight | GS-006, GS-008 | Blocking/warning fixtures |
| GS-010 | One analysis application service | GS-009 | End-to-end deterministic fixture |
| GS-011 | Run receipts and result catalogue | GS-010 | Hash/replay tests |
| GS-012 | UI workflow | GS-003, GS-006, GS-009, GS-011 | Browser workflow test |
| GS-013 | Release and capability audit | GS-012 | CI/release checklist |

## 9. Release gate

The first release must be called a **GAIAGENESIS Engineering & Analysis Preview** unless and until biological and engineering validation evidence supports a stronger claim. The preview can demonstrate project authoring, engineering graph definition, supported analysis orchestration and reproducible reporting. It cannot claim a validated closed biosphere.
