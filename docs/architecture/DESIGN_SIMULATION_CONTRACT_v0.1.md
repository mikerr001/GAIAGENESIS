# GAIAGENESIS Design–Simulation Exchange Contract v0.1

**Document ID:** GAIAGENESIS-DESIGN-SIMULATION-CONTRACT-001  
**Status:** Proposed contract; implementation must be reconciled with the existing canonical state, timing and adapter contracts.  
**Depends on:** Project Schema v1.0.0, scientific Master Specification, Chapter 15 adapter strategy.

## 1. Purpose

This contract defines how an engineering design becomes an executable study input, and how outputs return to the project without corrupting the design record or overstating model capability.

The engineering environment owns the physical/system definition. The biosphere simulation environment owns study configuration, model execution and result interpretation. The orchestration layer binds immutable snapshots of both.

## 2. Data flow

```text
Project + Design Revision
          |
          v
Engineering validation -----> Design diagnostics
          |
          v
Design snapshot (immutable)
          |
          +------ Scenario snapshot (immutable)
          |
          +------ Dataset snapshots + provenance
          |
          v
Study definition + model manifest pins
          |
          v
Preflight / capability / mapping checks
          |
          v
Adapter request(s) -> isolated model runtimes
          |
          v
Adapter responses -> schema + semantic validation
          |
          v
Canonical result mapping + conservation/time audits
          |
          v
Immutable run receipt + result catalogue
          |
          v
UI comparison / reports / new design variant
```

## 3. Snapshot identity and immutability

Every run must pin:
- project ID and project schema version;
- design revision ID and content hash;
- scenario ID and content hash;
- study ID and content hash;
- model ID, exact version, source commit and adapter version;
- parameter set and dataset hashes;
- execution environment and runtime version;
- coupling configuration, time origin, timestep and schedule;
- requested output variables and unit/basis mappings.

Once a run starts, these inputs are immutable. A design edit creates a new revision. A changed model or adapter version creates a new run identity. Historical results are never silently recomputed in place.

## 4. Design-to-model mapping

The mapping layer converts project-level component and connection records into model-specific parameters. It must be explicit, versioned and inspectable.

Each mapping entry contains:
- source object and property path;
- target model ID/version and input key;
- source unit and target unit;
- conversion expression or named conversion function;
- basis transformation (if any);
- required/optional status;
- default policy and provenance;
- applicability conditions;
- mapping version and tests.

A mapping must fail closed if a required input is missing, ambiguous, dimensionally incompatible or outside declared limits. It must not silently invent values from a component name or geometry guess.

## 5. Canonical variables and sign convention

Model adapters translate native variables to the GAIAGENESIS canonical variable dictionary. They do not mutate shared state directly.

The current project-wide accounting convention remains authoritative: positive transfer is source-to-destination; external inputs and outputs are explicit; units, elemental basis and time basis are declared. The canonical elemental state currently includes C, N, P, O and H2O as defined in the scientific Master Specification.

Every flux mapping must declare:
- canonical resource/element;
- source compartment and destination compartment;
- sign convention;
- quantity and unit;
- interval start/end or timestep;
- whether it is internal, external input or external output;
- native model variable and transformation;
- uncertainty/quality metadata where available.

Do not infer a flux from a state difference unless a documented balance derivation accounts for all other sources, sinks and numerical terms.

## 6. Time contract

Time is a physical model input, not merely a UI display preference.

A study declares:
- simulation start and end;
- timezone or explicit elapsed-time basis;
- base integration timestep;
- model-specific step requirements;
- sampling/output intervals;
- event schedule (light transitions, harvest, dilution, maintenance, control actions);
- coupling exchange interval;
- interpolation/aggregation policy for mismatched clocks.

The coupling layer owns the master clock. Each adapter declares whether it supports fixed-step, variable-step, event-driven or externally stepped execution. Unsupported time semantics block the study.

A coupling timestep must be selected from documented stability/resolution constraints and model contracts. It must not be chosen solely for UI convenience. Do not claim a universal timestep before model-specific numerical analysis.

## 7. Preflight gates

Preflight returns structured blockers and warnings, not a single unexplained boolean.

**Blocking conditions**
- invalid or unresolved design/scenario references;
- missing required model input;
- incompatible units or basis;
- model runtime unavailable;
- model licence or redistribution restriction not resolved for the selected execution mode;
- unsupported geometry/physics mapping;
- unsupported time semantics;
- missing required dataset or provenance;
- unapproved model version;
- requested claim exceeds evidence/applicability envelope.

**Warnings**
- optional input omitted;
- extrapolation or weakly supported parameter;
- synthetic or illustrative parameter;
- coarse temporal/spatial resolution;
- uncalibrated or unvalidated model;
- model outputs cannot represent a requested physical process;
- known numerical or runtime limitations.

A warning must never be silently converted into a validation pass.

## 8. Model result contract

A successful adapter response must contain:
- protocol and schema version;
- request ID and model identity/version;
- execution status;
- start/end time and declared time basis;
- output variable catalogue;
- data references or inline bounded result data;
- units and basis for every output;
- diagnostics and warnings;
- runtime metadata;
- hashes for request, response and output artefacts.

Malformed, incomplete or semantically inconsistent results are failures. An adapter exit code of zero is not sufficient evidence of a valid scientific result.

## 9. Result quality and maturity

Each output is tagged independently:
- IMPLEMENTED: a software path produces the output;
- TESTED: defined software tests exercise it;
- CALIBRATED: parameters were fitted against identified calibration data using a recorded method;
- VALIDATED: predictive performance was evaluated against independent evidence appropriate to the claim.

A model can be TESTED without being CALIBRATED or VALIDATED. A successful run does not upgrade scientific maturity.

## 10. Invalidation and reproducibility

A run remains a historical immutable record. A new run is required when any pinned input changes. The UI may show that a result is stale relative to the current design, but must preserve access to the historical run and clearly show the revision it represents.

Reproduction requires the exact model source/version, adapter, dependencies, runtime configuration and input artefacts. If a runtime is unavailable, mark the run as not reproducible in the current environment rather than substituting a different version.

## 11. Security and trust boundary

Uploaded models, scripts and datasets are untrusted inputs. They execute only through an isolated runner with controlled working directory, explicit permissions, timeout/resource limits where supported, captured logs and validated output. The UI must never execute arbitrary project content.

## 12. Acceptance tests

1. A design revision can be snapshotted and hashed deterministically.
2. A study pins design, scenario, model and dataset versions.
3. Missing required mapping blocks preflight.
4. Unit mismatch blocks preflight.
5. A supported mapping produces the exact expected converted value in a reference test.
6. Unsupported time semantics block preflight.
7. Adapter output with missing units is rejected.
8. Nonzero exit, timeout and malformed JSON produce distinct failure receipts.
9. A changed design revision marks previous results stale but does not alter them.
10. A synthetic model result remains labelled illustrative and cannot be presented as validated.
11. Conservation audit failures are visible and cannot be suppressed by the UI.
12. Re-running the same pinned deterministic fixture yields equivalent output within declared tolerance.
