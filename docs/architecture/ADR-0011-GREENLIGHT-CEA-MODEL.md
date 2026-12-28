# ADR-0011: Admit GreenLight as an optional controlled-environment model candidate

- **Status:** Accepted for optional upstream integration and evaluation; adapter and runtime smoke implemented; not admitted as a validated production model.
- **Date:** 2026-12-29
- **Upstream:** [davkat1/GreenLight](https://github.com/davkat1/GreenLight)
- **Pinned revision:** `d6282a1e60734a21502993366816c0acb4397e48`
- **Local path:** `tools/greenlight`
- **Licence:** BSD-3-Clause-Clear
- **Scope:** Dynamic greenhouse climate, energy and crop-growth model candidate for controlled-environment scenarios.

## Context

GAIAGENESIS needs a defensible model portfolio rather than one universal crop model. The current Energy Cascade AMI adapter provides an exploratory daily-step lettuce path, but its native units and physiological assumptions are not yet audited and it does not expose explicit nutrient-solution uptake states. The project therefore evaluated another actively maintained open-source greenhouse/crop modelling platform.

## Evidence reviewed

The pinned upstream project:

- Provides a Python framework for composing and solving dynamic models represented as ODEs.
- Includes greenhouse climate and energy models, including Katzin (2021) and Vanthoor (2011) model definitions.
- Includes a Vanthoor (2011) tomato crop model with explicit carbohydrate pools for fruit, leaves, stems and buffer pools, plus canopy/temperature states and documented equation references.
- Includes a coupled greenhouse/crop model definition and a standalone crop definition.
- Documents use of EnergyPlus weather data and includes a formatted Bleiswijk, Netherlands test-weather dataset.
- Uses a BSD-3-Clause-Clear licence.
- Declares NumPy, numexpr, SciPy, pandas, Matplotlib and tkcalendar dependencies; these must remain optional and isolated from the core application.

## Decision

Pin GreenLight as an optional upstream candidate for greenhouse climate/energy and tomato crop-growth studies. Preserve its source unchanged under `tools/greenlight`. The GAIAGENESIS adapter runs the documented Python API through the standard bounded subprocess contract. Its optional dependencies remain isolated from the core package.

Retain the existing scenario-specific model split:

- AquaCrop v7.3 for soil-water field / ASAL crop-water scenarios.
- Energy Cascade AMI for exploratory controlled-environment lettuce scenarios.
- GreenLight for greenhouse climate/energy and Vanthoor tomato crop-growth candidate scenarios.

The models are complementary, not interchangeable. Model selection is explicit per scenario and crop; no implicit switching or cross-model state inference is permitted.

## Limitations and non-claims

GreenLight is not a hydroponic nutrient-solution model. The reviewed Vanthoor crop model does not supply an explicit N/P uptake and nutrient-solution depletion subsystem. Its tomato parameterisation cannot be relabelled as lettuce, algae, or a generic crop model. The included weather reference is from the Netherlands, not Kenya, and does not establish Kenyan ASAL or underwater performance. The greenhouse model's assumptions must be reviewed before use for an underwater enclosure.

No native GreenLight outputs may enter canonical C/N/P/O/H2O pools until every proposed mapping has a traceable equation, native unit, area basis, time basis, sign convention and independent mass-balance audit.

The package's dependency footprint is heavier than the GAIAGENESIS core. Keep it optional; do not add its dependencies to the default install. A runtime smoke is an execution check only, not calibration or validation.

## Required acceptance gates

1. Confirm the exact submodule commit and BSD-3-Clause-Clear notice in the checkout.
2. Create a dedicated optional Python environment and run the upstream test suite.
3. Run the pinned default/reference model headlessly through the GAIAGENESIS adapter. **Implemented:** constant-weather one-day runtime smoke.
4. Verify output schema, finite values, time vector, solver success and deterministic provenance. **Implemented:** native CSV metadata and finite/monotonic output validation.
5. Trace key crop and greenhouse outputs to the cited equations and units.
6. Add scenario input contracts for weather, greenhouse structure, ventilation, heating/cooling, lighting and crop parameters.
7. Acquire quality-controlled Kenya-relevant weather inputs before any Kenya scenario result is interpreted.
8. Keep hydroponic nutrient uptake and algae coupling disabled until separately modelled and validated.

## Consequences

- One additional pinned submodule is added; upstream source remains independent.
- Optional greenhouse/crop capability expands, but the default application remains lightweight.
- The model portfolio is now explicit about crop and scenario specialisation.
- The headless adapter and reproducible constant-weather runtime smoke are implemented. The next task is model-output/unit audit and scenario-weather input integration.
