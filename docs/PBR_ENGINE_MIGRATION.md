# PBR Digital Biosphere engine migration

## Source and boundary

The existing PBR Digital Biosphere repository is preserved unmodified as the Git submodule tools/pbr-digital-biosphere, pinned to commit 465946b5557d85f452b0ee6b60eca6a35c85562d. GAIAGENESIS invokes its pbrbiosphere package through isolated adapters; the old src/gaiagenesis package in that repository is not imported because the new GAIAGENESIS package owns the canonical state, timing, provenance and adapter contracts.

The pinned repository has no LICENSE file observed at that commit. Treat it as internal source; no third-party redistribution rights are inferred.

## Preserved model inventory

- PBR-02: reduced well-mixed algae culture state for biomass, DIC, dissolved oxygen, nitrogen and phosphorus; fixed quota and reduced growth assumptions.
- PBR-03: KaiABC empirical phase-response oscillator for Synechococcus elongatus PCC 7942 only; not a molecular phosphorylation ODE and not transferable to Phaeodactylum.
- PBR-04: flat-panel geometry, one-dimensional optics, gas-transfer rates, lumped thermal rates and two-compartment exchange helper.
- PBR-02/PBR-04 coupled integration: biomass-dependent PAR attenuation, dissolved/headspace oxygen transfer and liquid temperature. Carbon gas transfer remains disabled because PBR-02 DIC and PBR-04 molecular CO2 are not interchangeable without carbonate speciation.
- PBR-04A: carbonate-only freshwater approximation, evidence register and holdout comparison framework. It is not yet appropriate for BG-11 or marine media without non-carbonate alkalinity and ionic-strength treatment.
- PBR-05: bounded recommendation-only supervisory logic with fail-closed sensor quality handling; automatic actuation remains disabled.
- PBR-06: constant-flux habitat inventory accounting for O2, CO2, water, N and P; not an atmosphere safety or occupancy model.
- Organism evidence keeps Synechococcus elongatus PCC 7942 and Phaeodactylum tricornutum separate. No KaiABC model is assigned to Phaeodactylum.

## Verified adapters and canonical snapshot mapping

PBR-02 requires explicit configuration for every parameter, initial pool, environment, solver option, culture volume and liquid density. PBR-02/PBR-04 additionally requires explicit flat-panel geometry, gas transfer, thermal parameters, light inputs and headspace oxygen. Both return time-series rows and canonical elemental-mass snapshots.

PBR-03 accepts explicit light transitions and phase-response curves for Synechococcus only. Its synthetic runtime smoke returned 73 phase rows. PBR-05 consumes a sensor snapshot and operating bands, returns a bounded NORMAL recommendation in the synthetic smoke, and hard-rejects automatic actuation permission. PBR-06 runs an explicit constant-flux inventory scenario and maps the final O2/CO2/N/P/water inventories into canonical elemental mass pools.

The PBR native-state bridge uses declared units: biomass X in g dry weight/L; DIC, dissolved O2, N and P in mmol/L; quotas qC/qN/qP in mmol element/g dry biomass. It converts each dissolved concentration and quota-derived biomass elemental concentration into kg using the relevant molar mass and explicit culture volume. Liquid water mass uses explicit volume and density. PBR-04 headspace O2 is converted from total mmol to elemental oxygen mass. The PBR-06 bridge maps CO2 carbon and oxygen separately, O2 oxygen, N, P and water. These are state snapshots only; they do not infer process fluxes or conservation claims.

GitHub Actions cloned all seven source submodules, passed 95 tests from the preserved PBR engine suite, and executed SIMOC, PBR-02, PBR-02/PBR-04, PBR-03, PBR-05 and PBR-06 against pinned runtimes. PBR-02 and PBR-02/PBR-04 each returned 11 rows; PBR-03 returned 73 rows; PBR-05 returned a NORMAL recommendation; PBR-06 returned 11 rows.

All outputs remain ARCH_EXPLORE / NOT_ASSESSED. PBR-02/PBR-04 CO2 gas transfer remains disabled pending carbonate speciation and alkalinity. PBR-05 is not a safety interlock. PBR-06 is not a human physiology or life-support model.

## Next migration steps

1. Select and integrate a crop physiology model appropriate to the underwater and Kenyan ASAL scenario families.
2. Couple mapped PBR snapshots to independently computed crop/process fluxes only after process rates and transfer ownership are explicit.
3. Keep PBR-03 organism-scoped; no transfer to Phaeodactylum.
4. Keep PBR-05 read-only and operator-confirmed; never turn its recommendation output into actuator commands.
5. Map PBR-06 inventories only after units, elemental basis and transfer ownership are explicit.
