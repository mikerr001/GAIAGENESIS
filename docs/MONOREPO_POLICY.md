# Monorepo policy — Chapter 15 implementation

**Governing principle:** monorepo as container, not code-level fusion.

## Ownership boundaries
- GAIAGENESIS owns canonical state, clock, sign conventions, coupling equations, orchestration, scenario definitions, verification, evidence registry and reports.
- Upstream projects remain separately maintained and unmodified in their own subdirectories or external checkouts.
- Each executable upstream project is isolated behind a GAIAGENESIS adapter and, where feasible, a separate process/container boundary.
- BioSim is reference-design material only and is not admitted as a runnable dependency.

## Runner contract
Adapters accept a versioned JSON request and return a versioned JSON result. The minimal envelope is:
```json
{"contract_version":"1.0.0","run_id":"example","params":{}}
```
and:
```json
{"contract_version":"1.0.0","run_id":"example","status":"success","result":{},"diagnostics":[],"provenance":{}}
```
Errors must be explicit and machine-readable. An adapter must not silently coerce units, discard unknown fields, invent defaults for required physical parameters or alter the canonical state/clock/sign conventions.

## Admission gate
Before upstream source is retained or executed, record:
1. canonical repository URL and project identity;
2. immutable revision/commit or release;
3. exact licence and licence file checksum;
4. language, runtime, dependencies and supported platforms;
5. source redistribution and modification obligations;
6. build/run instructions and a reproducible smoke test;
7. adapter mapping, units, limitations and provenance;
8. evidence status and known validation gaps.

A missing item blocks source admission. Licence labels in old planning documents are leads only, not verified legal conclusions.

## Process isolation
Separate containers do not automatically eliminate licence obligations. Do not combine source trees, copy code between projects or claim licence compatibility without review. Container images must be pinned by digest before being treated as reproducible dependencies.

## Execution semantics
The orchestrator schedules adapters. The coupling layer alone owns shared state and flux accounting. Adapters return tool-native results plus explicit mapping diagnostics; coupling applies validated mappings to the canonical state. Every run records code revision, tool revision, adapter version, configuration hash, units, clock, execution profile and evidence status.
