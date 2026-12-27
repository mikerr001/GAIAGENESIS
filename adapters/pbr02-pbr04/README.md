# PBR-02/PBR-04 coupled reactor adapter

**Status:** IMPLEMENTED / TESTED against the pinned PBR Digital Biosphere runtime.

This adapter exposes the existing PBR-02/PBR-04 coupled simulation from the isolated PBR Digital Biosphere source. It requires explicit geometry, gas-transfer, thermal, optical, biological, initial-state and light-schedule inputs.

It enables Beer-Lambert path-average PAR, dissolved/headspace O2 transfer and lumped liquid thermal dynamics. CO2 gas transfer is deliberately disabled: the PBR-02 DIC state and PBR-04 molecular dissolved CO2 are not interchangeable without carbonate speciation and alkalinity. It does not include crop growth or a structural/pressure-boundary model.

GitHub Actions executed the adapter against the pinned source and returned 11 rows. All parameters in the synthetic fixture remain ARCH_EXPLORE / NOT_ASSESSED. The run is software/runtime verification, not biological or engineering validation.
