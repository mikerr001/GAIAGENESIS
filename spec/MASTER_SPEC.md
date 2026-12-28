# GAIAGENESIS Master Specification — repository baseline

**Execution profile:** ARCH_EXPLORE unless a scenario explicitly selects another approved profile.
**Status:** repository architecture baseline; scientific model validation remains scoped and evidence-dependent.

## Mission
Develop an evidence-led digital twin for enclosed agriculture in harsh environments, with underwater and Kenyan ASAL scenario families as co-primary applications. Mars is secondary.

## Architectural invariants
1. Coupled algae–crop resource cycling is the intended architectural core; the algal loop is a resource-processing layer, not a standalone photobioreactor product.
2. GAIAGENESIS owns canonical shared state, time, units, flux sign conventions, coupling and orchestration.
3. External models remain isolated behind adapters and independently maintained source trees.
4. Every module and output carries an explicit maturity label: IMPLEMENTED, TESTED, CALIBRATED or VALIDATED.
5. ARCH_EXPLORE is a fidelity/execution profile, not a validation status. VALIDATED is always scoped to a specific model, organism/system, conditions and evidence.
6. Timing is first-class: light/dark schedules, hydraulic residence time, dilution/harvest timescales, crop/algae process rates, controller sampling and numerical timestep constraints must be represented.
7. Underwater and Kenyan ASAL are co-primary. Kenya boundary conditions include heat, dust, variable solar availability and maintenance constraints. Energy is a scenario input with storage, not a universal feasibility gate.
8. Mars is a secondary closure-rigor scenario.
9. Software tests are not biological or engineering validation.

## Current implementation baseline
- Generic inventory, reaction-extent and multi-inventory accounting: IMPLEMENTED / TESTED.
- Canonical C/N/P/O/H2O state vector and positive-direction resource flux balance: IMPLEMENTED / TESTED as generic elemental transfer accounting.
- PBR-02, PBR-02/PBR-04, PBR-03, PBR-05 and PBR-06 adapters: IMPLEMENTED / TESTED against pinned source; native concentration/biomass and habitat inventories map to canonical elemental mass snapshots. PBR-03 is Synechococcus-specific; PBR-05 is read-only; PBR-06 is constant-flux.
- Fixed-step clock and deterministic multi-rate schedule: IMPLEMENTED / TESTED as timekeeping primitives.
- Scenario/evidence validation, reference-run orchestration, reporting and CLI: IMPLEMENTED / TESTED.
- SIMOC adapter: IMPLEMENTED; pinned upstream runtime smoke TESTED; licence admission and canonical variable mapping pending.
- CNW-Grass: linked at an immutable revision; ADEL-Wheat reference adapter contract TESTED, runtime smoke pending. It is a field/soil wheat model, not an underwater crop model and not calibrated for Kenya.
- Other upstreams: linked or held according to the upstream register; no untested candidate is represented as integrated.

## Module contract
Each module must define: purpose, inputs, outputs, units, state ownership, assumptions, applicable domain, failure behaviour, tests, evidence requirements, maturity label and task receipt.

## Scenario families
- UNDERWATER: enclosed underwater agriculture concept class; no pressure-boundary or deployment claim.
- KENYAN_ASAL: arid/semi-arid enclosure concept class; site-specific data require provenance.
- MARS: secondary closed-loop stress-test scenario.

## Model fidelity
ARCH_EXPLORE outputs are illustrative and must not be described as predictive. VALIDATED claims require species/system-specific evidence, calibrated parameters, documented conditions, uncertainty and independent verification.
