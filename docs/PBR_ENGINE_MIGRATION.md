# PBR Digital Biosphere engine migration

## Source and boundary

The existing PBR Digital Biosphere repository is preserved unmodified as the Git submodule tools/pbr-digital-biosphere, pinned to commit 465946b5557d85f452b0ee6b60eca6a35c85562d. GAIAGENESIS invokes its pbrbiosphere package through isolated adapters; the old src/gaiagenesis package in that repository is not imported because the new GAIAGENESIS package owns the canonical state, timing, provenance and adapter contracts.

The pinned repository has no LICENSE file observed at that commit. Treat it as internal source; no third-party redistribution rights are inferred.

## Preserved model inventory

- PBR-02: reduced well-mixed algae culture state for biomass, DIC, dissolved oxygen, nitrogen and phosphorus; fixed quota and reduced growth assumptions.
- PBR-03: KaiABC circadian phase/entrainment scaffold, organism-specific and not transferable to Phaeodactylum.
- PBR-04: flat-panel geometry, one-dimensional optics, gas-transfer rates, lumped thermal rates and two-compartment exchange helper.
- PBR-02/PBR-04 coupled integration: biomass-dependent PAR attenuation, dissolved/headspace oxygen transfer and liquid temperature. Carbon gas transfer remains disabled because PBR-02 DIC and PBR-04 molecular CO2 are not interchangeable without carbonate speciation.
- PBR-04A: carbonate-only freshwater approximation, evidence register and holdout comparison framework. It is not yet appropriate for BG-11 or marine media without non-carbonate alkalinity and ionic-strength treatment.
- PBR-05: bounded recommendation-only supervisory logic with fail-closed sensor quality handling; automatic actuation remains disabled.
- PBR-06: lumped habitat inventory accounting for O2, CO2, water, N and P; not an atmosphere safety or occupancy model.
- Organism evidence keeps Synechococcus elongatus PCC 7942 and Phaeodactylum tricornutum separate. No KaiABC model is assigned to Phaeodactylum.

## First adapter: PBR-02

The PBR-02 adapter requires explicit configuration for every parameter, initial pool, environment and solver option. It returns time-series rows and provenance identifying the exact source commit. It marks the run ARCH_EXPLORE / NOT_ASSESSED and emits explicit limitations.

The synthetic adapter fixture is only a software smoke input. Its parameters are not validated biological measurements. The PBR-02 model does not include a gas headspace or kLa transfer and is not the full underwater/ASAL digital twin.

## Next migration steps

1. Run the preserved PBR package tests from the pinned submodule in CI.
2. Verify the PBR-02 adapter against the actual pinned source runtime.
3. Expose the existing PBR-02/PBR-04 coupled simulation through a separate adapter, retaining its explicit carbon-transfer limitation.
4. Integrate PBR-03 circadian outputs only as a distinct organism-scoped subsystem.
5. Keep PBR-05 read-only and operator-confirmed; never turn its recommendation output into actuator commands.
6. Map PBR-06 inventories into the canonical C/N/P/H2O state only after units, elemental basis and transfer ownership are explicit.
