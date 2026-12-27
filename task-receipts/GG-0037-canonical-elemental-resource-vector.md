# GG-0037 — Canonical elemental resource vector and balance

**Status:** IMPLEMENTED / TESTED (generic accounting layer).

Added a versioned state vector for C, N, P and H2O pools, a positive-direction flux contract, and a coupled resource balance engine. All pools use mass units; volume-to-mass conversion is deliberately rejected unless an explicit density model is introduced. External inputs/outputs are explicit, resource identity is checked across endpoints, evidence references are validated, and overdraw fails closed.

A synthetic algae-loop fixture exercises all four resource balances. The fixture is not a biological model and its rates are not calibrated. No photosynthesis, nutrient uptake, growth, respiration, hydraulic transport or crop kinetics are inferred.
