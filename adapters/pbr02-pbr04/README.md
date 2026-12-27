# PBR-02/PBR-04 coupled reactor adapter

**Status:** IMPLEMENTED; fake-runner contract tests added; pinned-runtime smoke pending.

This adapter exposes the existing PBR-02/PBR-04 coupled simulation from the isolated PBR Digital Biosphere source. It requires explicit geometry, gas-transfer, thermal, optical, biological, initial-state and light-schedule inputs.

It enables Beer-Lambert path-average PAR, dissolved/headspace O2 transfer and lumped liquid thermal dynamics. CO2 gas transfer is deliberately disabled: the PBR-02 DIC state and PBR-04 molecular dissolved CO2 are not interchangeable without carbonate speciation and alkalinity. It does not include crop growth or a structural/pressure-boundary model.

All parameters in the synthetic fixture are illustrative. Results are ARCH_EXPLORE / NOT_ASSESSED and are not calibrated or validated.
