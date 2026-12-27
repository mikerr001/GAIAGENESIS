# GG-0037 — Canonical elemental resource vector and balance

**Status:** IMPLEMENTED / TESTED (generic accounting layer).

Added a versioned state vector for C, N, P and H2O pools, a positive-direction flux contract, and a coupled resource balance engine. The synthetic fixture exercises explicit DIC-to-algae and algae-to-crop carbon transfer, analogous nitrogen and phosphorus transfer, and separate water transfers to algae and crop pools.

All pools use mass units; volume-to-mass conversion is deliberately rejected without an explicit density model. External inputs/outputs are explicit, resource identity is checked across endpoints, evidence references are validated, and overdraw fails closed.

The fixture is not a biological model. Rates are arbitrary synthetic values and are not calibrated. No photosynthesis, nutrient uptake, growth, respiration, hydraulic transport or crop kinetics are inferred.
