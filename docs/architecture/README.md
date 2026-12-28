# GAIAGENESIS Architecture Documentation

This directory contains the product architecture and implementation planning documents for GAIAGENESIS.

## Document map

| Document | Purpose | Status |
|---|---|---|
| [Master Product & System Architecture v0.3](MASTER_PRODUCT_SYSTEM_ARCHITECTURE_v0.3.md) | Product vision, project lifecycle, Engineering Design Environment, Biosphere Simulation Environment, data/evidence, model ecosystem, UI, deployment, verification, security, workflows, detailed contracts and acceptance criteria | Proposed architecture supplement |
| [Implementation Blueprint v0.1](IMPLEMENTATION_BLUEPRINT_v0.1.md) | Proposed package boundaries, application service contracts, persistence behaviour, UI-to-service workflow, user stories and build order | Proposed implementation companion |
| [Architecture Decision Register v0.1](DECISION_REGISTER_v0.1.md) | Explicit proposed decisions, rationale, consequences, alternatives and unresolved choices | Proposed decisions; none marked accepted |\n| [Project Schema v1.0](PROJECT_SCHEMA_v1.0.md) | Canonical project package, identity, revision, provenance and validation invariants | Proposed persistence contract; JSON Schema supplied |\n| [Design–Simulation Exchange Contract v0.1](DESIGN_SIMULATION_CONTRACT_v0.1.md) | Immutable design/scenario snapshots, model mappings, time, preflight and result semantics | Proposed integration contract |\n| [First Vertical Slice Plan v0.1](FIRST_VERTICAL_SLICE_PLAN_v0.1.md) | Work packages, acceptance gates, test matrix and first implementation tickets | Proposed delivery plan |

## Authority and precedence

1. The GAIAGENESIS Master Specification and its approved scientific/engineering commitments remain authoritative for the scientific coupling architecture, canonical state, timing, evidence status, scenario boundaries and Chapter 15 repository strategy.
2. The Master Product & System Architecture expands the product and platform vision. It must not silently override the Master Specification.
3. The Implementation Blueprint translates the product architecture into proposed software boundaries and build tasks. It is subordinate to both specifications.
4. Detailed contracts (for example coupling, timing, schemas, adapters, geometry, data and validation) govern their respective technical domains once approved and must remain consistent with the higher-level documents.

## Status discipline

These documents contain a mixture of:
- existing repository facts;
- agreed architectural direction;
- proposed design decisions;
- planned capabilities;
- unresolved technical choices.

A proposal is not implemented merely because it is documented. The repository README, tests, capability registry and implementation receipts should be updated as software changes.

## Recommended reading order

1. Master Product & System Architecture.
2. Implementation Blueprint.
3. Existing scientific Master Specification.
4. Dedicated coupling, timing, adapter, data and validation contracts.
5. Current repository README for implementation status and executable commands.
