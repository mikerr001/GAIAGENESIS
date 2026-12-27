# v0.4.0 core migration receipt

**Status:** IMPLEMENTED / TESTED for the recovered core migration.

The recovered v0.4.0 source archive checksum matches its checksum manifest. Its original source tree passed 119 tests locally on Python 3.13.5. The migrated branch restores the full original regression modules and additional adapter tests.

## Migrated modules

- package identity/version and runtime/dependency metadata;
- strict domain errors and dimensional unit registry;
- inventory balance and conservative multi-inventory transfer accounting;
- fixed-step integer simulation clock and deterministic LCM multi-rate event planner;
- worst-case interval propagation and stoichiometric reaction-extent accounting;
- scenario and evidence registry validation;
- reference-run orchestration, reporting and CLI;
- synthetic underwater and Kenyan ASAL fixtures, network/reaction examples and JSON schemas;
- versioned JSON adapter contract, fail-closed subprocess runner and SIMOC adapter.

## Verification

- GitHub Actions on Ubuntu / Python 3.12: **129 passed**.
- GitHub Actions on Windows / Python 3.12: **129 passed**.
- Wheel and source distribution builds: passed on both platforms.
- Clean virtual-environment wheel installation, package schema validation and CLI scenario validation: passed on both platforms.
- Six direct upstream Git submodules cloned at their exact pinned commits: passed.
- SIMOC-ABM pinned runtime: installed and executed through the GAIAGENESIS subprocess adapter for a two-step smoke run; returned a valid partial result and provenance.

## Scientific and legal boundaries

The migrated core is generic analytical accounting and timekeeping. It is not coupled algae–crop kinetics, calibrated organism physiology, validated reactor physics, a safety case, or a human life-support model. The SIMOC smoke test uses an upstream preset solely to test the adapter/runtime boundary, not as a GAIAGENESIS scenario.

SIMOC GPL-3.0 redistribution admission remains pending. Other linked upstreams remain pending tool-specific adapters and admission. Tubular PBR remains unintegrated because its pinned source currently lacks a callable parameterized interface. No biological or engineering validation is claimed.
