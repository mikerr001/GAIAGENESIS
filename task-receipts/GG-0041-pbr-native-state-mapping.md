# GG-0041 — PBR native state to canonical elemental mass mapping

**Status:** IMPLEMENTED / TESTED.

Added an explicit bridge from PBR-02/PBR-04 native concentrations and biomass quotas to the GAIAGENESIS canonical C/N/P/O/H2O state vector. The conversion uses native units documented by the PBR source: mmol element/L, g dry biomass/L and mmol element/g dry biomass quotas. It requires explicit culture volume and liquid density. Dissolved/headspace O2 is represented as elemental oxygen mass.

The bridge returns a state snapshot only. It does not infer process fluxes, crop pools, CO2 transfer or a conservation claim. Synthetic mapping tests verify molar-mass and density conversions. Runtime adapter tests exercise the mapping against both pinned PBR model paths.
