# Coupling contract — canonical elemental resource accounting

## Purpose

The first coupling layer provides auditable transfer accounting across the intended algae–crop architecture. It establishes state ownership, resource identity, flux direction, unit conversion, evidence provenance and conservation checks before biological process models are connected.

## Current resource IDs

| ID | Conserved quantity | Canonical accounting unit |
|---|---|---|
| C | Elemental carbon mass | kg C |
| N | Elemental nitrogen mass | kg N |
| P | Elemental phosphorus mass | kg P |
| H2O | Water mass | kg H2O |

Pools may represent DIC-carbon, algae biomass carbon, crop biomass carbon, nutrient nitrogen, algae/crop nitrogen, phosphate phosphorus, algae/crop phosphorus, reservoir water or culture/crop water. The pool label does not imply a kinetic model.

## Flux direction

Positive rate means source-to-destination transfer. External input: source_pool = null. External output: destination_pool = null. Both null is invalid. Rates must be finite, non-negative and unit-labelled. Internal endpoints must be known pools with the same resource ID. The engine does not infer reverse flow from negative values.

## Conservation audit

For each resource, the balance engine computes the net state change from declared transfers and audits:

    R = Q_final - Q_initial - Q_external,net

The residual must be within a scale-aware numerical tolerance. An overdrawn pool fails closed. No missing state or flux is replaced with zero.

## Timing and coupling order

The current balance operation is a constant-rate accounting interval. The caller supplies duration and time unit. The multi-rate planner provides deterministic integer-tick event schedules for future process solvers; it does not execute or interpolate them. When process models are admitted, the orchestrator will sequence them at declared rates and exchange only versioned state deltas at synchronization barriers.

## Example

    gaiagenesis couple configs/coupled/algae_crop_synthetic.json --output results/coupled/example.json

The example is explicitly synthetic. Its rates exist only to exercise C/N/P/H2O accounting and algae-to-crop transfer paths. They are not measured, literature-derived, calibrated or predictive.

## Explicit non-claims

The engine does not calculate photosynthesis, respiration, nutrient uptake, biomass growth, mineralization, gas transfer, hydraulic residence-time dynamics, transpiration, light response, heat transfer or crop yield. Those require separately specified process models, species/system applicability, parameters, evidence and tests. Software conservation tests do not validate biology or engineering.
