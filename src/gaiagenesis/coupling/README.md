# Coupling layer

**Owner:** GAIAGENESIS core.

The coupling layer is the single authority for canonical shared state, flux sign conventions, unit normalization, conservation accounting and cross-model exchange. Adapters must not mutate the canonical state directly. Coupling applies only explicitly mapped, dimensionally compatible, validated fluxes.

Required module contract: state vector version, field units, sign convention, transfer semantics, conservation domains, timestep alignment, missing-data behaviour and tests.
