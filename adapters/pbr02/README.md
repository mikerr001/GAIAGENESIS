# PBR-02 adapter

**Status:** IMPLEMENTED / TESTED against the pinned PBR Digital Biosphere runtime.

The adapter requires explicit PBR parameters, initial state, environment, solver, culture volume and liquid density. It returns native time-series rows plus a canonical elemental-mass snapshot. The bridge converts DIC, dissolved N/P/O2 and biomass quotas (mmol element/gDW) into kg elemental pools; it also computes liquid water mass from explicit volume and density.

The snapshot is not a flux ledger and does not infer crop pools or transfer rates. The PBR-02 reduced model has no gas headspace or kLa transfer. Outputs remain ARCH_EXPLORE / NOT_ASSESSED.
