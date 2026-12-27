# PBR-02/PBR-04 coupled reactor adapter

**Status:** IMPLEMENTED / TESTED against the pinned PBR Digital Biosphere runtime.

This adapter exposes the existing coupled PBR-02/PBR-04 simulation. It requires explicit geometry, gas-transfer, thermal, optical, biological, initial-state and light-schedule inputs. It enables Beer-Lambert path-average PAR, dissolved/headspace O2 transfer and lumped liquid thermal dynamics.

The result includes a canonical elemental-mass snapshot for C, N, P, O and H2O. Dissolved and headspace O2 are converted to elemental oxygen mass. CO2 gas transfer remains deliberately disabled because PBR-02 DIC and PBR-04 molecular CO2 are not interchangeable without carbonate speciation and alkalinity. It does not include crop growth or structural/pressure-boundary safety.

GitHub Actions executed the adapter against the pinned source and returned 11 rows. All parameters in the synthetic fixture remain ARCH_EXPLORE / NOT_ASSESSED.
