# Upstream integration plan and current disposition

**Policy:** keep each upstream project unmodified and independently versioned. A pinned submodule establishes source identity only. It does not confer legal clearance or scientific applicability.

| Candidate | Submodule | Scientific/software role | Decision now | Next admission gate |
|---|---|---|---|---|
| PBR Digital Biosphere | tools/pbr-digital-biosphere | Internal PBR-02 reduced algae culture model; PBR-02/PBR-04 coupled reactor, carbonate, circadian, supervisory and habitat modules | PBR-02, PBR-02/PBR-04, PBR-03, PBR-05 and PBR-06 adapters IMPLEMENTED / TESTED; 95 preserved engine tests pass; native snapshots map to canonical C/N/P/O/H2O pools | Couple snapshots to crop/process fluxes only after independent crop model and transfer rates are specified |
| SIMOC-ABM | tools/simoc-abm | Python agent-based habitat model | Wrapper IMPLEMENTED; real pinned-runtime smoke TESTED | Review GPL-3.0 redistribution obligations; map native variables and units before coupling |
| Tubular PBR | tools/tubular-photobioreactor-model | Julia CSTR-PFR model for Dunaliella salina | LINKED; adapter not implemented | Current source is a top-level solve/sensitivity script without a callable parameterized API |
| FarmingPy | tools/farmingpy | Precision-agriculture data and APSIM integration | LINKED; adapter pending | Select specific APSIM/data workflows; not a generic crop physiology model |
| CNW-Grass | tools/cnwgrass | ADEL-Wheat/Soissons functional-structural field crop model | LINKED; adapter contract tested; runtime smoke pending | Evaluate as a wheat/soil ASAL reference only; no hydroponic or underwater claim, no P state, no Kenya calibration |
| OpenAlea.Core | tools/openalea-core | Plant architecture framework | LINKED; model package not selected | Select one package and assess its own licence, species, units and interface |
| Pomona | tools/pomona | Sensor ingest, quality checks and agronomy suggestions | LINKED; adapter pending | Read-only sensor mapping; validate timestamps, units, calibration and quality flags |
| Agronaut | tools/agronaut | Aquaponics/hydroponics calculator and agronomy agent | LINKED; adapter pending | Isolate deterministic calculations and verify units |
| SERENITY | none | Design-time greenhouse synthesis / optimization | HOLD | Verify repository identity, access, licence and runnable interface |
| MAGMA | none | MATLAB microbial/algal growth application | BLOCKED | No use or deployment without required written authorization |
| BioSim | none | Conceptual reference | REFERENCE ONLY | No executable dependency planned |

The internal PBR source is pinned at commit 465946b5557d85f452b0ee6b60eca6a35c85562d. It is preserved unmodified in its own submodule. Its legacy src/gaiagenesis namespace is not loaded; GAIAGENESIS owns the new canonical state and adapter contracts.

The PBR-02 reduced culture model does not include a gas headspace or kLa. The PBR-02/PBR-04 coupled interface is a distinct model with optical, O2 transfer and lumped thermal rates; CO2 gas transfer is deliberately disabled pending carbonate speciation. PBR-04A carbonate chemistry uses a freshwater carbonate-only approximation and is not yet suitable for BG-11 or marine medium. PBR-03 KaiABC evidence is organism-specific; no transfer to Phaeodactylum is permitted. PBR-05 is recommendation-only, with automatic actuation disabled. PBR-06 is an inventory ledger, not an atmosphere safety model.
