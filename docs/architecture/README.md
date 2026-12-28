# GAIAGENESIS Architecture Documentation

This directory contains the product architecture and implementation planning documents for GAIAGENESIS.

## Document map

| Document | Purpose | Status |
|---|---|---|
| [Master Product & System Architecture v0.3](MASTER_PRODUCT_SYSTEM_ARCHITECTURE_v0.3.md) | Product vision, project lifecycle, Engineering Design Environment, Biosphere Simulation Environment, data/evidence, model ecosystem, UI, deployment, verification, security, workflows, detailed contracts and acceptance criteria | Proposed architecture supplement |
| [Implementation Blueprint v0.1](IMPLEMENTATION_BLUEPRINT_v0.1.md) | Proposed package boundaries, application service contracts, persistence behaviour, UI-to-service workflow, user stories and build order | Proposed implementation companion |
| [Architecture Decision Register v0.1](DECISION_REGISTER_v0.1.md) | Explicit proposed decisions, rationale, consequences, alternatives and unresolved choices | Proposed decisions; none marked accepted |
| [Project Schema v1.0](PROJECT_SCHEMA_v1.0.md) | Canonical project package, identity, revision, provenance and validation invariants | Proposed persistence contract; JSON Schema supplied |
| [Design–Simulation Exchange Contract v0.1](DESIGN_SIMULATION_CONTRACT_v0.1.md) | Immutable design/scenario snapshots, model mappings, time, preflight and result semantics | Proposed integration contract |
| [First Vertical Slice Plan v0.1](FIRST_VERTICAL_SLICE_PLAN_v0.1.md) | Work packages, acceptance gates, test matrix and first implementation tickets | Proposed delivery plan |
| [ADR-0009: Replicad CAD kernel](ADR-0009-REPLICAD-CAD-KERNEL.md) | Selection and safeguards for the browser parametric solid-geometry kernel | Accepted; initial box/cylinder workbench implemented |
| [ADR-0010: Scenario-specific crop models](ADR-0010-SCENARIO-CROP-MODELS.md) | AquaCrop v7.3 for ASAL field scenarios and Energy Cascade for controlled-environment lettuce exploration | Both subprocess adapters implemented; scientific mappings pending |
| [ADR-0011: GreenLight CEA model](ADR-0011-GREENLIGHT-CEA-MODEL.md) | Optional GreenLight greenhouse climate/energy and Vanthoor tomato crop model candidate | Upstream pinned; subprocess adapter, native-output checks and constant-weather runtime smoke implemented |
| [Replicad Geometry Kernel Integration Contract v0.1](../integrations/REPLICAD_KERNEL_INTEGRATION_v0.1.md) | Versioned SI geometry request/result boundary, allow-listed feature recipes and acceptance tests | Initial box/cylinder worker implemented; project integration in progress |
| [Scenario-Specific Crop Model Integration Contract v0.1](../integrations/CROP_MODEL_SCENARIO_BOUNDARY_v0.1.md) | Model-specific input/output boundaries, daily timing and scientific mapping rules for field and enclosed crop models | Both subprocess adapters implemented; scientific mappings pending |

## Authority and precedence

1. The GAIAGENESIS Master Specification and its approved scientific/engineering commitments remain authoritative for the scientific coupling architecture, canonical state, timing, evidence status, scenario boundaries and Chapter 15 repository strategy.
2. The Master Product & System Architecture expands the product and platform vision. It must not silently override the Master Specification.
3. The Implementation Blueprint translates the product architecture into proposed software boundaries and build tasks. It is subordinate to both specifications.
4. Detailed contracts (for example coupling, timing, schemas, adapters, geometry, data and validation) govern their respective technical domains once approved and must remain consistent with the higher-level documents.

## Status discipline

These documents contain a mixture of existing repository facts, agreed architectural direction, adopted decisions, proposed design decisions, planned capabilities and unresolved technical choices. A proposal is not implemented merely because it is documented. The repository README, tests, capability registry and implementation receipts should be updated as software changes.

## Recommended reading order

1. Master Product & System Architecture.
2. Implementation Blueprint.
3. Existing scientific Master Specification.
4. Dedicated coupling, timing, adapter, data and validation contracts.
5. Current repository README for implementation status and executable commands.
