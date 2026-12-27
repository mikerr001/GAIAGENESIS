# GAIAGENESIS

**Evidence-led digital-twin framework for coupled algae–crop resource cycling in harsh environments.**

This is the dedicated GAIAGENESIS monorepo, following Chapter 15: **monorepo as container, not code-level fusion**. Underwater and Kenyan arid/semi-arid enclosure scenarios are co-primary; Mars is a secondary closure-rigor scenario.

## Current implementation

The branch contains the migrated v0.4.0 software core and the Chapter 15 integration boundary.

- **IMPLEMENTED:** dimensional unit registry, inventory balance, multi-inventory conservative transfer accounting, fixed-step integer clock, deterministic multi-rate schedule, worst-case interval propagation, stoichiometric reaction-extent accounting.
- **IMPLEMENTED:** scenario/evidence validation, reference-run orchestration, report generation, CLI, synthetic underwater and Kenyan ASAL fixtures.
- **IMPLEMENTED:** versioned JSON adapter envelope and fail-closed subprocess runner.
- **IMPLEMENTED:** six immutable upstream Git submodule links.
- **IMPLEMENTED / TESTED (wrapper only):** SIMOC-ABM JSON adapter. It requires an explicit upstream config and returns external records; it does not write into GAIAGENESIS canonical state.
- **PENDING:** upstream runtime/licence admission, native unit mappings and end-to-end adapter tests for each candidate.
- **NOT IMPLEMENTED / NOT VALIDATED:** coupled algae–crop kinetics, calibrated organism parameters, validated environmental/structural models, field performance or human life-support claims.

The recovered v0.4.0 source archive checksum matches its manifest and its original local test suite passed 119 tests on Python 3.13.5. The GitHub branch has its own CI; consult the latest workflow run before treating the current head as passing.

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

SIMOC adapter runtime dependencies are optional:

```bash
python -m pip install -e ".[simoc]"
```

Run the SIMOC adapter from the repository root using a request JSON document on stdin:

```bash
python adapters/simoc-abm/runner.py < request.json > result.json
```

The request `params.config` must be a complete SIMOC `AgentModel.from_config` configuration. The adapter does not silently select a Mars preset.

## Architecture and ownership

GAIAGENESIS owns canonical shared state, simulation clock, flux sign conventions, coupling, orchestration, evidence governance and reporting. External models remain independent upstream projects under `tools/`; each adapter under `adapters/` translates between that model's native API and the versioned JSON runner contract. Adapters may not redefine or silently mutate the canonical shared state.

See [Chapter 15 policy](docs/MONOREPO_POLICY.md), [v0.4.0 migration receipt](docs/V040_CORE_MIGRATION.md), [upstream integration plan](docs/UPSTREAM_INTEGRATION_PLAN.md), and [pinned upstream register](spec/upstream-register.yaml).

## Scientific and licensing boundaries

A Git submodule is a pinned source link, not proof of an integrated model. A wrapper test is not an upstream runtime test. Software tests verify software behaviour only; they do not establish biological performance, crop yield, nutrient uptake, gas exchange, reactor safety, pressure-vessel safety, underwater suitability or field validation.

MAGMA is blocked by its checked-in licence terms. SERENITY remains on hold pending repository identity/access verification. BioSim is reference-only. Each other upstream's licence and transitive dependency conditions must be reviewed before redistributing or packaging it. Synthetic examples remain explicitly synthetic.
