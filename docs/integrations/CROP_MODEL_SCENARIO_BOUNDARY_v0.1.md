# Scenario-Specific Crop Model Integration Contract v0.1

**Status:** AquaCrop, Energy Cascade and GreenLight sources pinned; all three subprocess adapters implemented. GreenLight constant-weather runtime smoke is in CI; scientific mappings, calibration and validation remain pending.
**Decision:** [ADR-0010](../architecture/ADR-0010-SCENARIO-CROP-MODELS.md).

## Model selection

| Scenario domain | Selected upstream model | Local path | Intended role | Explicit exclusions |
|---|---|---|---|---|
| Kenya ASAL field | AquaCrop v7.3 (Fortran) | `tools/aquacrop` | Herbaceous crop yield response to soil-water, fertility and salinity conditions | Hydroponics, underwater greenhouse, algae physiology |
| Enclosed / controlled environment | Energy Cascade Models (AMI first) | `tools/energy-cascade-models` | Exploratory daily-step lettuce growth under controlled climate forcing | Nutrient-solution uptake, N/P balances, validated underwater production |
| Enclosed greenhouse / tomato candidate | GreenLight Katzin 2021 / Vanthoor 2011 | `tools/greenlight` | Dynamic greenhouse climate/energy and tomato crop-growth candidate | Lettuce/algae physiology, hydroponic N/P uptake, Kenya/underwater validation |

## Common adapter envelope

Every crop model adapter uses the versioned GAIAGENESIS runner contract and records:
- upstream repository and exact commit;
- adapter version and runtime/compiler version;
- immutable input dataset hashes and parameter-set version;
- scenario identifier and time basis;
- model-native outputs with native units preserved;
- output maturity label and known limitations;
- structured failure with no partial result publication.

No model may mutate canonical shared state directly.

## AquaCrop v7.3 boundary

AquaCrop is a field soil-crop-water model. Its inputs are the model's own project/list files, climate records, soil profile, crop file, management, initial conditions and other scenario files. A GAIAGENESIS adapter must generate or validate a complete AquaCrop project package before execution.

The upstream Ottawa testcase is a software regression fixture only. It is not a Kenyan calibration dataset. A Kenya ASAL scenario requires traceable local weather and soil inputs, crop calendars, field management, and parameter provenance. AquaCrop's v7.3 source includes fertility and salinity routines; scenario configuration must explicitly represent them rather than silently using defaults.

The GAIAGENESIS `adapters/aquacrop/runner.py` accepts a workspace-relative `project_package` identifier, a timeout and a scenario ID. It resolves the package only under `GAIAGENESIS_WORKSPACE` (default `data/workspace`), rejects path traversal and symlinks, verifies `LIST/ListProjects.txt`, validates project-file references, runs the pinned executable without a shell, and returns hashed native `.OUT` artefacts. Set `GAIAGENESIS_AQUACROP_EXECUTABLE` to the compiled v7.3 executable if it is not at the default submodule build path. The adapter does not parse the native output files or infer crop/resource fluxes. See `configs/aquacrop/project_package_request.json` for the request envelope.

## Energy Cascade boundary

The upstream model currently reads daily CSV columns:
- `t`: day index / days after seeding;
- `TEMP`: daily air temperature (°C);
- `RH`: relative humidity (%);
- `PPFD`: photosynthetic photon flux density (µmol m⁻² s⁻¹);
- `CO2`: atmospheric CO2 concentration (ppm);
- `H`: photoperiod (h);
- `P_ATM`: atmospheric pressure (kPa).

The upstream source derives model duration from the number of rows plus a fixed 14-day offset. That behaviour must be made explicit in the adapter and not mistaken for a freely configurable lifecycle. The initial integration smoke exercises AMI only; it does not endorse CAV/BOS/EC for production.

## GreenLight boundary

The optional `adapters/greenlight/runner.py` exposes the pinned GreenLight API through the versioned subprocess envelope. It supports two allow-listed tomato profiles: Katzin (2021) greenhouse plus Vanthoor tomato crop, and standalone Vanthoor tomato crop. The weather input is either an explicit workspace-contained CSV in GreenLight's native format or `null`, which selects upstream constant-weather defaults for a software smoke only. External inputs are hashed; run artifacts are isolated by run ID. Output parsing validates the three-row native metadata header, finite numeric values and a strictly increasing native `Time` vector. Native columns, descriptions and units are preserved; no resource flux mapping is performed. The optional runtime is installed separately with `python -m pip install -e tools/greenlight`. See `adapters/greenlight/README.md`.

## Time coupling

- AquaCrop operates on daily field-management and crop-water processes.
- Energy Cascade is currently exposed as daily records.
- GreenLight emits native-time trajectories (seconds in the selected reference profiles); do not downsample or aggregate into daily coupling records without an explicit integration policy and conservation-aware aggregation.
- The master coupling clock must use a timestep compatible with these outputs or explicitly hold/interpolate according to a documented policy. No sub-daily growth response may be invented from daily records.
- Irrigation, nutrient-solution circulation, photoperiod and control sampling remain separate faster processes.

## Canonical resource mapping

A mapping table is not approved yet. In particular, native biomass, `DOP`, `DTR`, `DCG`, `CGR`, soil-water, evapotranspiration and yield columns cannot be assigned to C/N/P/O/H2O pools based on their names alone. Before mapping, trace source equations, dimensional units, crop area/plant density basis, water content basis, dry-matter basis and daily integration convention.

N and P uptake require explicit crop nutrient processes or measured nutrient balance data; do not infer them from carbon assimilation or dry biomass.

## Verification status

The repository includes separate runtime smoke workflows:
- AquaCrop: build the pinned Fortran source, run the upstream Ottawa testcase and compare generated outputs with reference files (excluding the documented output creation date line).
- Energy Cascade: execute AMI against a synthetic daily forcing fixture and verify required output columns, finiteness and positive crop growth/O2 proxy.
- GreenLight: execute the pinned Katzin/Vanthoor greenhouse-tomato profile headlessly for one day using constant-weather defaults; validate the native CSV structure, finite outputs and increasing time vector. This is an execution smoke only.

Passing these tests establishes software execution only. Calibration, validation, unit verification and scenario applicability remain NOT ASSESSED until their separate evidence gates pass.
