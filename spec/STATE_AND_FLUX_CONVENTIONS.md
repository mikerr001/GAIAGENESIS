# Canonical state and flux conventions

**Status:** IMPLEMENTED / TESTED for generic C, N, P, O and H2O elemental transfer accounting. Biological process rates, calibration and validation are not implemented.

## Canonical resource vector v1.0

- C — elemental carbon mass across declared carbon pools.
- N — elemental nitrogen mass across declared nitrogen pools.
- P — elemental phosphorus mass across declared phosphorus pools.
- O — elemental oxygen mass, including oxygen represented by dissolved/headspace O2 pools.
- H2O — water mass across liquid, crop, algae and other explicitly declared water pools.

Every pool has a stable pool_id, resource_id, non-negative quantity, mass unit, evidence class and optional source ID. Supported mass units are those in the core unit registry. A volume unit such as litres is rejected for elemental balances unless a separately validated density conversion is introduced; the engine never silently converts volume to mass.

## Flux contract

Every flux has a stable flux_id, resource_id matching both internal endpoints, source_pool and destination_pool, finite non-negative rate and explicit rate_unit (mass/time), evidence class, optional source ID and optional process ID.

**Sign convention:** the rate is always non-negative and acts from source to destination. A null source denotes an external input. A null destination denotes an external output. Both endpoints null is invalid. Internal fluxes must connect pools of the same resource. Negative rates are rejected rather than reinterpreted as reverse flow.

## Conservation

For each resource independently:

    final_total = initial_total + external_input - external_output

Internal transfers cancel at the resource-total level. The engine reports the initial total, final total, net external transfer and residual in kilograms, then checks a scale-aware numerical tolerance. Pool overdraw fails closed; no negative pool is clamped into a plausible value.

## Time

Every balance request declares positive duration and a time unit. Flux rates support seconds, minutes, hours and days through the shared unit registry. The fixed-step clock uses integer ticks; the multi-rate planner schedules partitions against an LCM synchronization interval. These are timekeeping and schedule primitives, not a numerical integration solver.

## Ownership and maturity

GAIAGENESIS owns this state vector and all sign conventions. External adapters return native results and mapping metadata; they cannot mutate canonical pools directly. The generic resource-transfer engine is IMPLEMENTED / TESTED. The PBR mapping layer converts native concentrations and quotas to elemental-mass snapshots, but does not infer fluxes. No biological uptake, photosynthesis, growth, respiration, transpiration, mineralization, gas transfer, hydraulics or crop yield is inferred. No module is marked CALIBRATED or VALIDATED.
