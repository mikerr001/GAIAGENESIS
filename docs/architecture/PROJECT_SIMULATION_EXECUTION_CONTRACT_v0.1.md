# Project simulation execution contract v0.1

**Status:** IMPLEMENTED for project-level selection and execution of registered subprocess adapters, request/result provenance, and self-contained study receipts. Scientific calibration and cross-model coupling remain separate work.

## 1. Workflow

A project study is executed from a specific immutable design revision and scenario snapshot. The preflight checks project integrity, geometry inputs and selected model IDs. A selected model must exist in the explicit registry and expose an allow-listed adapter path. Analytical-core-only entries are not selectable as subprocess models.

The browser study panel accepts one or more model IDs and a JSON object keyed by model ID. Each entry may contain:
- params: the exact adapter-specific parameter object;
- context: optional adapter context;
- timeout_seconds: positive and no greater than 600 seconds.

The server constructs the versioned adapter envelope. The request cannot select a command, executable, working directory or script path. Model execution passes through the existing bounded ProcessAdapter with shell execution disabled.

## 2. Receipt structure

Each project run receipt preserves:
- run ID and creation timestamp;
- complete design revision and scenario snapshots;
- canonical hashes of the design and scenario;
- geometry and optional elemental-accounting results;
- each selected model's ID, display name, engine, pinned source repository/revision/licence, adapter path, maturity and execution profile;
- exact JSON request and request SHA-256;
- exact adapter response and result SHA-256 on success;
- failure status and diagnostic text if the adapter fails;
- explicit evidence status NOT_ASSESSED and model limitations;
- final receipt SHA-256.

The project run directory stores one JSON receipt per run. The receipt is self-contained; a later project edit does not mutate a historical run's design or scenario snapshot.

## 3. Execution and failure semantics

- A successful adapter response retains its native output payload; the orchestrator does not reinterpret native units or infer canonical resource fluxes.
- An adapter failure is recorded as failed. It is never converted into a successful empty result.
- If several models are selected, all are attempted sequentially; the overall execution status is success only when every selected model returns success, otherwise partial_or_failed.
- Adapter timeouts are finite and bounded by the configured process timeout.
- A project study with no selected models remains a geometry/graph study, optionally with the separate canonical inventory-transfer ledger.

## 4. Time and coupling boundary

Native time bases remain model-specific and are recorded in the model registry. This layer does not resample or synchronize hourly, daily, seconds-based or fixed-step models. It does not automatically couple model outputs, infer C/N/P/O/H2O fluxes, or reconcile state variables with different definitions and units.

Before a model can contribute fluxes to the canonical algae-crop resource cycle, a separate mapping contract must define:
- state and flux variables, sign conventions and units;
- compartment and process boundaries;
- native timestep, sampling, interpolation and aggregation;
- conservation closure and residual tolerances;
- evidence class, source provenance and parameter calibration;
- test fixtures and independent reference outputs.

## 5. Maturity and evidence

Software execution and scientific validity are separate axes. Registry maturity uses IMPLEMENTED, TESTED, CALIBRATED and VALIDATED. Execution profile describes intended use such as ARCH_EXPLORE or ACCOUNTING_ONLY. Every model run remains NOT_ASSESSED for scientific evidence unless an explicit calibration/validation process is separately attached.

A passing adapter smoke proves that a software path executed for the tested input. It does not prove model applicability to underwater agriculture, Kenya ASAL conditions, hydroponics, algae-crop coupling, human life support or any other untested domain.
