# GAIAGENESIS

**Evidence-led digital-twin framework for coupled algae–crop resource cycling in harsh environments.**

This is the dedicated GAIAGENESIS monorepo, following Chapter 15: **monorepo as container, not code-level fusion**. Underwater and Kenyan arid/semi-arid enclosure scenarios are co-primary; Mars is a secondary closure-rigor scenario.

## Current implementation

The branch contains the migrated v0.4.0 software core and the Chapter 15 integration boundary.

- **IMPLEMENTED:** dimensional unit registry, inventory balance, multi-inventory conservative transfer accounting, fixed-step integer clock, deterministic multi-rate schedule, worst-case interval propagation and stoichiometric reaction-extent accounting.
- **IMPLEMENTED:** scenario/evidence validation, reference-run orchestration, report generation, CLI, synthetic underwater and Kenyan ASAL fixtures.
- **IMPLEMENTED:** versioned JSON adapter envelope and fail-closed subprocess runner.
- **IMPLEMENTED / TESTED:** six immutable upstream Git submodules clone at their pinned commits.
- **IMPLEMENTED / TESTED:** SIMOC-ABM JSON subprocess adapter; actual pinned upstream runtime smoke passed. The adapter requires an explicit SIMOC configuration and returns external model records; it does not write into GAIAGENESIS canonical state.
- **PENDING:** formal upstream licence admission and native variable/unit mappings; adapters for Tubular PBR, FarmingPy, OpenAlea model packages, Pomona and Agronaut.
- **NOT IMPLEMENTED / NOT VALIDATED:** coupled algae–crop kinetics, calibrated organism parameters, validated environmental/structural models, field performance or human life-support claims.

**Verification:** GitHub Actions passed **129 tests on Ubuntu/Python 3.12 and 129 tests on Windows/Python 3.12**. Wheel and source distribution builds passed on both platforms; clean virtual-environment wheel installs, packaged-schema checks and CLI smoke tests passed. A separate upstream workflow cloned all six submodules at exact pins and executed the SIMOC adapter against the actual pinned runtime.

The recovered v0.4.0 source archive checksum also matches its manifest and its original test suite passed 119 tests locally on Python 3.13.5.

## Clone and initialize

Clone with submodules so the pinned upstream repositories are checked out at their recorded commits:

```bash
git clone --recurse-submodules https://github.com/mikerr001/GAIAGENESIS.git
cd GAIAGENESIS
git checkout feature/chapter-15-monorepo-foundation
git submodule status
python -m pip install -e ".[dev]"
python -m pytest
```

If you already cloned without submodules:

```bash
git submodule update --init --recursive
```

To install the SIMOC runtime as well:

```bash
python -m pip install -e ".[simoc]"
python -m pip install -e tools/simoc-abm
```

Run the SIMOC adapter from the repository root using a request JSON document on stdin:

```bash
python adapters/simoc-abm/runner.py < request.json > result.json
```

The request `params.config` must be a complete SIMOC `AgentModel.from_config` configuration. The adapter does not silently select a Mars preset. The CI preset is only a runtime smoke fixture, not a GAIAGENESIS scenario.

## Architecture and ownership

GAIAGENESIS owns canonical shared state, simulation clock, flux sign conventions, coupling, orchestration, evidence governance and reporting. External models remain independent upstream projects under `tools/`; each adapter under `adapters/` translates between that model's native API and the versioned JSON runner contract. Adapters may not redefine or silently mutate the canonical shared state.

See [Chapter 15 policy](docs/MONOREPO_POLICY.md), [v0.4.0 migration receipt](docs/V040_CORE_MIGRATION.md), [upstream integration plan](docs/UPSTREAM_INTEGRATION_PLAN.md), and [pinned upstream register](spec/upstream-register.yaml).

## Scientific and licensing boundaries

A Git submodule is a pinned source link, not proof of scientific applicability. A runtime smoke verifies execution and the adapter boundary only. Software tests do not establish biological performance, crop yield, nutrient uptake, gas exchange, reactor safety, pressure-vessel safety, underwater suitability or field validation.

SIMOC GPL-3.0 redistribution admission remains pending. Tubular PBR is not integrated because its pinned Julia script lacks a callable parameterized API. FarmingPy, OpenAlea.Core, Pomona and Agronaut have distinct data/framework/sensor/calculator roles and need specific adapter scopes. MAGMA is blocked by its checked-in licence terms; SERENITY remains on hold pending repository identity/access verification; BioSim is reference-only. Synthetic examples remain explicitly synthetic.
