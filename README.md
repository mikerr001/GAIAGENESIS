# GAIAGENESIS

**Evidence-led digital-twin framework for coupled algae–crop resource cycling in harsh environments.**

This is the dedicated GAIAGENESIS monorepo, following Chapter 15: **monorepo as container, not code-level fusion**. Underwater and Kenyan arid/semi-arid enclosure scenarios are co-primary; Mars is a secondary closure-rigor scenario.

## Current implementation

- **IMPLEMENTED / TESTED:** dimensional unit registry, inventory balance, multi-inventory transfer accounting, stoichiometric reaction-extent accounting, fixed-step clock and deterministic multi-rate schedule.
- **IMPLEMENTED / TESTED:** canonical elemental resource state vector for C, N, P, O and H2O, positive source-to-destination flux contract, and per-resource conservation audits.
- **IMPLEMENTED / TESTED:** explicit synthetic algae-to-crop transfer paths for carbon, nitrogen, phosphorus, oxygen and water.
- **IMPLEMENTED / TESTED:** PBR native-state bridge converting biomass quotas and mmol/L concentrations to kg elemental pools, including liquid water and PBR-04 headspace oxygen. This is a snapshot mapping, not inferred fluxes.
- **IMPLEMENTED / TESTED:** scenario/evidence validation, reference-run orchestration, reporting, CLI, synthetic underwater/Kenyan ASAL fixtures.
- **IMPLEMENTED / TESTED:** versioned JSON adapter envelope and fail-closed subprocess runner.
- **IMPLEMENTED / TESTED:** seven immutable Git submodules, including the existing PBR Digital Biosphere source, clone at their pinned commits.
- **IMPLEMENTED / TESTED:** SIMOC-ABM adapter executed against the actual pinned upstream runtime.
- **IMPLEMENTED / TESTED:** PBR-02 and PBR-02/PBR-04 adapters executed against the pinned PBR Digital Biosphere runtime; the preserved PBR engine regression suite passes 95 tests.
- **PENDING:** coupling mapped PBR snapshots to independently computed crop/process fluxes; formal SIMOC GPL-3.0 admission; adapters for Tubular PBR, FarmingPy, OpenAlea model packages, Pomona and Agronaut.
- **NOT IMPLEMENTED / NOT VALIDATED:** biological calibration, species-specific validation, crop performance, validated environmental/structural models, field performance or human life-support claims.

**Verification:** GitHub Actions passed **151 tests on Ubuntu/Python 3.12 and 151 tests on Windows/Python 3.12**. Wheel and source-distribution builds, clean wheel installs, packaged-schema checks and CLI smoke tests passed on both platforms. The upstream workflow cloned all seven source submodules, passed **95 tests** from the preserved PBR engine, and completed SIMOC, PBR-02 and PBR-02/PBR-04 runtime adapter smokes. Each PBR adapter returned 11 rows.

## Clone and initialize

    git clone --recurse-submodules https://github.com/mikerr001/GAIAGENESIS.git
    cd GAIAGENESIS
    git checkout feature/chapter-15-monorepo-foundation
    git submodule status
    python -m pip install -e ".[dev]"
    python -m pytest

If already cloned without submodules:

    git submodule update --init --recursive

Install optional PBR and SIMOC runtimes:

    python -m pip install -e ".[simoc,pbr]"
    python -m pip install -e tools/simoc-abm

## Run the accounting tools

    gaiagenesis validate configs/underwater/reference_scenario.json
    gaiagenesis network configs/network/two_inventory_transfer.example.json
    gaiagenesis reaction configs/reactions/water_formation.example.json
    gaiagenesis couple configs/coupled/algae_crop_synthetic.json

Run PBR adapters using JSON request envelopes on stdin:

    python adapters/pbr02/runner.py < configs/pbrbiosphere/pbr02_request.json > results/pbr02.json
    python adapters/pbr02-pbr04/runner.py < configs/pbrbiosphere/pbr02_pbr04_request.json > results/pbr02-pbr04.json

The coupled resource example exercises C/N/P/O/H2O conservation and explicit algae-to-crop transfer paths. Its rates are synthetic placeholders, not biological parameters or predictions. PBR-02/PBR-04 CO2 gas transfer is deliberately disabled pending suitable carbonate speciation.

## Architecture and ownership

GAIAGENESIS owns canonical shared state, simulation clock, flux sign conventions, coupling, orchestration, evidence governance and reporting. External models remain independent source projects under tools/; adapters under adapters/ translate their native APIs into the versioned JSON runner contract. Adapters may not redefine or silently mutate canonical shared state.

See the Chapter 15 policy, coupling contract, PBR engine migration note, v0.4.0 migration receipt, upstream integration plan and pinned upstream register.

## Scientific and licensing boundaries

A Git submodule is a pinned source link, not proof of scientific applicability. A runtime smoke verifies execution and the adapter boundary only. Generic elemental transfer accounting is not biological kinetics. Software tests do not establish crop yield, nutrient uptake, gas exchange, reactor safety, underwater suitability or field validation.

The PBR source repository has no LICENSE file at the pinned revision; treat it as internal source. SIMOC GPL-3.0 redistribution admission remains pending. Tubular PBR is not integrated because its pinned Julia script lacks a callable parameterized API. FarmingPy, OpenAlea.Core, Pomona and Agronaut have distinct data/framework/sensor/calculator roles and require specific adapter scopes. MAGMA is blocked by its checked-in licence terms; SERENITY remains on hold; BioSim is reference-only.
