# Coupling contract — canonical elemental resource accounting

## Purpose

The first coupling layer provides auditable transfer accounting across the intended algae–crop architecture. It establishes state ownership, resource identity, flux direction, unit conversion, evidence provenance and conservation checks before biological process models are connected.

## Current resource IDs

| ID | Conserved quantity | Canonical accounting unit |
|---|---|---|
| C | Elemental carbon mass | kg C |
| N | Elemental nitrogen mass | kg N |
| P | Elemental phosphorus mass | kg P |
| O | Elemental oxygen mass, including O2 pools | kg O |
| H2O | Water mass | kg H2O |

## Flux direction

Positive rate means source-to-destination transfer. External input: source_pool = null. External output: destination_pool = null. Both null is invalid. Rates must be finite, non-negative and unit-labelled. Internal endpoints must be known pools with the same resource ID. The engine does not infer reverse flow from negative values.

## Conservation audit

For each resource, the balance engine computes the net state change from declared transfers and audits:

    R = Q_final - Q_initial - Q_external,net

The residual must be within a scale-aware numerical tolerance. An overdrawn pool fails closed. No missing state or flux is replaced with zero.

## PBR state bridge

PBR-02 native units are explicit: biomass X in g dry weight/L; DIC, dissolved O2, N and P in mmol/L; quotas qC/qN/qP in mmol element/g dry biomass. The bridge converts each concentration to elemental mass using:

    mass_kg = concentration_mmol_per_L * culture_volume_L * molar_mass_mg_per_mmol / 1,000,000

Biomass elemental pools use X * q_element before applying the same conversion. Liquid water mass uses volume_L * density_kg_per_m3 / 1000. O2 is represented as elemental oxygen mass using 31.998 mg/mmol O2. PBR-04 headspace O2 is already a total mmol quantity and is converted without multiplying by liquid volume.

The bridge returns a versioned state snapshot only. It does not infer fluxes, crop pools, CO2 gas transfer, or a conservation claim. PBR-02/PBR-04 carbon gas transfer remains disabled pending carbonate speciation and alkalinity.

## Timing and coupling order

The current balance operation is a constant-rate accounting interval. The caller supplies duration and time unit. The multi-rate planner provides deterministic integer-tick event schedules for future process solvers; it does not execute or interpolate them. When process models are admitted, the orchestrator will sequence them at declared rates and exchange only versioned state deltas at synchronization barriers.

## Example

    gaiagenesis couple configs/coupled/algae_crop_synthetic.json --output results/coupled/example.json

The example is explicitly synthetic. Its rates exist only to exercise C/N/P/O/H2O accounting and algae-to-crop transfer paths. They are not measured, literature-derived, calibrated or predictive.

## Explicit non-claims

The engine does not calculate photosynthesis, respiration, nutrient uptake, biomass growth, mineralization, gas transfer, hydraulic residence-time dynamics, transpiration, light response, heat transfer or crop yield. Those require separately specified process models, species/system applicability, parameters, evidence and tests. Software conservation tests do not validate biology or engineering.
