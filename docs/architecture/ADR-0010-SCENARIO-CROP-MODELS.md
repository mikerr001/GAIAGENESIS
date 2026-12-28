# ADR-0010: Use scenario-specific crop models instead of a universal crop model

- **Status:** Accepted source-selection decision; Energy Cascade AMI and AquaCrop project-package subprocess adapters are implemented; native output parsing, unit audits, calibration and validation remain in progress.
- **Date:** 2026-12-29
- **Scope:** Crop-growth model selection for controlled-environment and Kenyan arid/semi-arid field scenarios.

## Context

GAIAGENESIS has two primary environmental classes that require different crop-system abstractions:

1. Enclosed/controlled-environment cultivation, including underwater greenhouse-style agriculture. Root-zone water and nutrients are delivered by engineered systems; canopy climate, light, CO2 and humidity drive crop growth.
2. Kenyan arid and semi-arid field agriculture. Soil water storage, rainfall, irrigation, soil properties, fertility, salinity, crop calendars and weather are first-order model inputs.

No single crop model should be forced to represent both domains. The software must preserve each model's process assumptions and limitations and must not infer missing physiology from another model.

## Decision

Adopt two complementary upstream source projects behind independent GAIAGENESIS adapters:

### A. FAO AquaCrop v7.3 — field / ASAL crop-water scenarios

- Upstream: [KUL-RSDA/AquaCrop](https://github.com/KUL-RSDA/AquaCrop)
- Pinned revision: `0e653273fff32fdba01c4555a5f6e21adc707094`
- Local path: `tools/aquacrop`
- Version: AquaCrop v7.3 (Fortran source)
- Licence: BSD-3-Clause
- Role: field-scale herbaceous crop yield response to soil-water availability, with soil fertility and salinity processes available in the v7.3 source.
- Evidence: the upstream repository includes a reproducible testcase and reference output files; the source can be built with GNU Fortran.

Use AquaCrop for ASAL field scenarios only. It is not a hydroponic root-zone model, photobioreactor model, or underwater greenhouse model. Its standard testcase is Ottawa, Canada; passing that test proves executable/regression behaviour only, not Kenya-specific performance.

### B. Energy Cascade Models — controlled-environment lettuce exploration

- Upstream: [donaldscoon/Energy_Cascade_Models](https://github.com/donaldscoon/Energy_Cascade_Models)
- Pinned revision: `c0f5f3e890732ac1416ec8bbb1eb90e444e81e90`
- Local path: `tools/energy-cascade-models`
- Licence: MIT
- Role: exploratory daily-step controlled-environment crop growth models derived from published Energy Cascade approaches. The repository describes crop biomass, photosynthesis, oxygen-production and transpiration outputs and is parameterised for lettuce.
- Initial smoke target: the upstream `AMI` function only.

The Energy Cascade source is not yet an accepted scientific production model. Its repository has no formal test suite or environment lock. The current implementation contains assumptions and code paths requiring review: the AMI `t_A` input is recorded but not used to drive its growth calculation; the CAV/BOS variants recalculate canopy closure instead of using the passed argument and include a break path around undefined senescence values; the simulation duration is inferred from input-row count plus a fixed 14-day offset. The output units and exact meaning of `DOP` and `DTR` must be traced to the cited equations and independently checked before mapping them to canonical resource pools.

## Why two models

- AquaCrop's field soil-water, fertility and salinity domain is appropriate for the ASAL field problem; it should not be repurposed as a hydroponic model.
- Energy Cascade's controlled-environment crop physiology is closer to the enclosed agriculture problem; it should not be treated as a soil-water or nutrient-solution model.
- Both are independent upstream projects and remain unchanged under `tools/`. GAIAGENESIS owns adapters, scenario mappings, provenance, timing and coupling.
- This split prevents a misleading universal model abstraction and makes scenario-specific assumptions visible.

## Coupling policy

Neither model may write directly to the canonical shared state. Each adapter must return native outputs plus provenance, time basis, units and evidence labels. A dedicated mapping layer may translate only independently verified fluxes into the canonical C/N/P/O/H2O state vector.

Until the audit is complete:
- do not convert Energy Cascade `DOP`, `DCG`, `DTR`, `CGR` or biomass outputs into canonical kg/day pools;
- do not infer N or P uptake from crop biomass;
- do not infer hydroponic nutrient depletion from AquaCrop soil-water outputs;
- do not treat AquaCrop yield or transpiration as measured Kenya scenario performance;
- do not couple the two models' native state vectors by matching column names.

## Required evidence and acceptance gates

1. Both pinned source projects initialise at their exact Git revisions.
2. AquaCrop v7.3 compiles from source and reproduces the upstream testcase outputs within the documented timestamp exception.
3. Energy Cascade AMI executes on a synthetic climate fixture and returns finite, non-empty daily output; this is a runtime smoke only.
4. A separate scientific review records every model output's equation, source, native unit, time basis, area basis, crop/cultivar assumptions and uncertainty.
5. Crop parameter sets are versioned by species/cultivar and scenario; missing parameters fail closed.
6. ASAL project inputs are sourced and quality-controlled for weather, soil texture/hydraulic properties, salinity, fertility, planting dates and field management.
7. Enclosed-system crop inputs include air temperature, humidity, CO2, PPFD, photoperiod, root-zone conditions and plant density; the model's assumed non-limiting nutrient/water conditions are made explicit.
8. Independent calibration and validation data are available before any scenario-specific performance claim.
9. Only after unit and mass-balance audits may adapter outputs feed the canonical resource coupling layer.

## Consequences

- Two more pinned submodules are added; the repository now contains eleven upstream source projects.
- AquaCrop requires a Fortran toolchain for source builds; the Python application remains independent of Fortran until its adapter is invoked.
- Energy Cascade requires NumPy and pandas in its isolated smoke environment; those dependencies are not added to the core application.
- The first crop-model smoke workflows verify source execution and reference regression, not scientific validity.
- Crop physiology and scenario validation remain explicit major work packages.
