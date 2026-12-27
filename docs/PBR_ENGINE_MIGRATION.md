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

## Verified adapters and canonical snapshot mapping

PBR-02 requires explicit configuration for every parameter, initial pool, environment, solver option, culture volume and liquid density. PBR-02/PBR-04 additionally requires explicit flat-panel geometry, gas transfer, thermal parameters, light inputs and headspace oxygen. Both return time-series rows and exact source revision provenance.

The canonical bridge uses the model's declared units: biomass X in g dry weight/L; DIC, dissolved O2, N and P in mmol/L; quotas qC/qN/qP in mmol element/g dry biomass. It converts each dissolved concentration and quota-derived biomass elemental concentration into kg using the relevant molar mass and explicit culture volume. Water mass uses explicit liquid volume and density. PBR-04 headspace O2 is converted from total mmol to elemental oxygen mass. Oxygen is represented as resource O, not as a separate O2 species balance.

This bridge produces a state snapshot only. It does not infer process fluxes, crop pools, CO2 gas transfer or a conservation claim. PBR-02/PBR-04 CO2 gas transfer remains disabled pending carbonate speciation and alkalinity.

GitHub Actions cloned all seven source submodules, passed 95 tests from the preserved PBR engine suite, and executed both adapters against the pinned source. Each synthetic smoke returned 11 rows. All outputs remain ARCH_EXPLORE / NOT_ASSESSED.

## Next migration steps

1. Couple mapped PBR snapshots to independently computed crop/process fluxes only after process rates and transfer ownership are explicit.
2. Integrate PBR-03 circadian outputs only as a distinct organism-scoped subsystem.
3. Keep PBR-05 read-only and operator-confirmed; never turn its recommendation output into actuator commands.
4. Map PBR-06 inventories only after units, elemental basis and transfer ownership are explicit.
