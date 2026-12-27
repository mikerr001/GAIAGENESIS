# Canonical state and flux conventions

**Status:** contract requirements; field definitions and numerical values remain to be completed in the coupling implementation.

1. Every state variable has a stable identifier, physical dimension, canonical unit, compartment/owner, admissible domain and evidence status.
2. Every flux has a stable identifier, source, destination, conserved quantity, canonical unit per time, positive direction and sign convention.
3. Positive transfer is defined relative to an explicitly declared source-to-destination direction. External inputs and outputs are separate boundary fluxes.
4. Adapters return native observations/results plus mapping metadata; they do not set canonical flux signs.
5. Coupling rejects missing units, incompatible dimensions, unknown state identifiers, duplicate transfer identifiers and unapproved conversions.
6. Conservation audits are performed independently for each conserved quantity and declared boundary.
7. No missing value is silently replaced with zero. No invalid inventory is clipped to a plausible range.
8. State and flux schemas are versioned. A breaking change requires a migration note and tests.
