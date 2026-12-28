# Upstream tool sources

GAIAGENESIS keeps independently maintained projects under this directory as pinned Git submodules. The orchestrator and adapters own the integration boundary; upstream source trees are not merged into the core package.

## Pinned upstreams

| Path | Upstream | Intended role | Admission boundary |
|---|---|---|---|
| `simoc-abm` | [overthesun/simoc-abm](https://github.com/overthesun/simoc-abm) | Habitat / crew-agent reference simulation | GPL-3.0 redistribution review and variable/unit mapping pending |
| `tubular-photobioreactor-model` | [Leukwarmpotato/tubular-photobioreactor-model](https://github.com/Leukwarmpotato/tubular-photobioreactor-model) | Photobioreactor modelling reference | Callable parameterized runner and validation pending |
| `farmingpy` | [TwinYields/farmingpy](https://github.com/TwinYields/farmingpy) | Agricultural data and model utilities | Bounded adapter scope pending |
| `openalea-core` | [openalea/core](https://github.com/openalea/core) | Plant-modelling workflow infrastructure | Bounded adapter scope pending |
| `pomona` | [okyanu/pomona](https://github.com/okyanu/pomona) | Crop/plant modelling reference | Bounded adapter scope pending |
| `agronaut` | [Rekin226/Agronaut](https://github.com/Rekin226/Agronaut) | Agricultural modelling / workflow reference | Bounded adapter scope pending |
| `pbr-digital-biosphere` | [mikerr001/PBR-Digital-Biosphere](https://github.com/mikerr001/PBR-Digital-Biosphere) | GAIAGENESIS photobioreactor research modules | Internal source; pinned revision has no LICENSE file |
| `cnwgrass` | [openalea/cnwgrass](https://github.com/openalea/cnwgrass) | ADEL-Wheat/Soissons plant reference model | Field/soil scope only; not a hydroponic crop model |
| `replicad` | [sgenoud/replicad](https://github.com/sgenoud/replicad) | Browser exact-solid CAD kernel | MIT package plus LGPL-2.1-only OpenCascade dependency; preserve notices |
| `aquacrop` | [KUL-RSDA/AquaCrop](https://github.com/KUL-RSDA/AquaCrop) | Soil-water crop model for ASAL field scenarios | BSD-3-Clause; not a hydroponic root-zone model |
| `energy-cascade-models` | [donaldscoon/Energy_Cascade_Models](https://github.com/donaldscoon/Energy_Cascade_Models) | Exploratory controlled-environment lettuce model | MIT; native units and physiology assumptions require audit |
| `greenlight` | [davkat1/GreenLight](https://github.com/davkat1/GreenLight) | Dynamic greenhouse climate/energy and tomato-crop model candidate | BSD-3-Clause-Clear; optional runtime, scenario data and crop assumptions require audit |

## Integration rules

- Pin every submodule to an explicit commit; do not track moving upstream branches.
- Keep model-specific environments optional and isolated from the lightweight core install.
- Preserve upstream licences and notices; do not assume a public repository permits unrestricted redistribution.
- Each adapter must expose a versioned JSON request/result contract, deterministic provenance, explicit units and time basis, bounded execution, and fail-closed errors.
- A successful runtime smoke proves execution only. Calibration and validation require independent, scenario-relevant evidence.
- Never infer canonical C/N/P/O/H2O fluxes from native outputs until equations, units, area bases, time bases and sign conventions have been audited.
