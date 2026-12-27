# v0.4.0 core migration receipt

**Status:** IMPLEMENTED / TESTED for the recovered core, canonical resource accounting and first upstream adapters.

The recovered v0.4.0 source archive checksum matches its checksum manifest. Its original source tree passed 119 tests locally on Python 3.13.5. The migrated branch restores the original regression modules and adds new state, coupling and adapter contracts.

## Migrated modules
- dimensional unit registry, inventory balance and conservative multi-inventory transfer accounting;
- fixed-step integer clock, deterministic multi-rate planner and worst-case interval propagation;
- stoichiometric reaction-extent accounting;
- canonical C/N/P/O/H2O state vector, positive-direction resource fluxes and per-resource conservation audit;
- PBR-02 and PBR-02/PBR-04 native state snapshots mapped into elemental mass pools; PBR-06 habitat inventory mapping;
- scenario/evidence validation, reference-run orchestration, reporting and CLI;
- synthetic underwater and Kenyan ASAL fixtures, network/reaction examples and JSON schemas;
- versioned JSON adapter contract and fail-closed subprocess runner;
- SIMOC-ABM, PBR-02, PBR-02/PBR-04, PBR-03, PBR-05 and PBR-06 isolated process adapters; CNW-Grass ADEL-Wheat adapter contract tested, runtime pending.

## Verification
- Ubuntu / Python 3.12: 164 tests passed; wheel/sdist builds and clean wheel install passed.
- Windows / Python 3.12: 164 tests passed; wheel/sdist builds and clean wheel install passed.
- Eight direct source submodules cloned at exact pins.
- Preserved PBR Digital Biosphere suite: 95 tests passed.
- SIMOC runtime smoke passed.
- PBR-02 and PBR-02/PBR-04 runtime smokes passed; each returned 11 rows.
- PBR-03 phase smoke passed; 73 rows.
- PBR-05 read-only supervisor smoke passed; NORMAL decision and no actuation.
- PBR-06 habitat inventory smoke passed; 11 rows.

## Scientific and legal boundaries

The generic core provides accounting and timekeeping, not biological process kinetics. PBR-02 is a reduced well-mixed culture model. PBR-02/PBR-04 adds optics, O2 phase transfer and lumped thermal dynamics but disables CO2 transfer pending carbonate speciation. PBR-03 is Synechococcus-specific; PBR-05 is recommendation-only; PBR-06 is constant-flux inventory accounting. None is calibrated or validated. The internal PBR repository has no LICENSE file at the pinned revision; SIMOC GPL-3.0 redistribution admission remains pending. No biological or engineering validation is claimed.
