# RRM-01 — Crop-Residue Resource Recovery Module Contract v0.1

**Module:** Resource Recovery Module (RRM-01)  
**Status:** ARCH_EXPLORE  
**Role:** process non-edible crop/algal biomass into nutrient-bearing liquid, microbial biomass, residual solids and carbon-containing gas streams.  
**Scope:** resource-processing layer of the coupled algae–crop architecture. This is not an algae photobioreactor model.

## 1. Design principle

The module must distinguish **mineral recovery**, **organic-carbon conversion**, **gas transfer**, **microbial biomass formation**, **residual solids**, and **crop nutrient response**. These are coupled but not interchangeable. A reduction in dry mass is not automatically biodegradation; a nutrient concentration is not a nutrient mass; a nutrient-bearing effluent is not automatically safe or complete crop feed.

Supported process modes are separate selectable pathways:
- WATER_LEACHING
- AEROBIC_MINERALIZATION_CSTR
- ASH_ACID_RECONSTITUTION
- ANAEROBIC_DIGESTION_YEAST_NITRIFICATION

Do not average their parameters or treat them as one continuous unit operation unless a specific staged process and its transfer streams are explicitly modelled.

## 2. Evidence basis and current limits

| Evidence source | Measured/reported capability | Limitation |
|---|---|---|
| NASA-TM-113078 (1993) | Crop-specific P/K/Ca/Mg/Mn/Fe/Cu/Zn recovery for leaching and ash reconstitution; Table 2 mean and SD, n=3; wheat growth response; solution composition | Nitrogen in residue biomass not measured; no full residue-to-effluent N balance; organic carbon can inhibit crop growth |
| NASA-CR-202467 / SAE-TP-941501 (1994) I-SAB | 8 L aerobic CSTR; kLa 0.007–0.014 s⁻¹; 35 s mixing time; eight short process runs; Table 1 carbon-to-CO2-C and dry-weight loss; effluent mineral concentrations; 5-minute monitoring described | No raw 5-minute logger export; no replicated factorial design established; dry-weight loss confounds residual solids, microbial biomass and mineral release |
| NASA-TM-107557 | Crop-specific leachate solubilization and broad nutrient-demand supply estimates | Abstract-level summary only; not element-specific mass recovery |
| NASA three-stage anaerobic residue process | 8 L anaerobic, 2 L yeast, 0.5 L nitrifier stages; HRTs and process outputs described | NTRS full text unavailable; nitrogen losses to denitrification/volatilization not fully accounted |
| Vaz et al. (2026) yearlong pilot raceways | Published seasonal N/P/C mass-balance method, 15-minute environmental telemetry, biomass elemental composition | Underlying data confidential; literature benchmark only; HRT and reactor identity partly confounded |

These are analogues from crop-residue and wastewater systems. They do not calibrate algae-mediated nutrient recovery or the proposed underwater enclosure.

## 3. Input contract

Every run must provide, or explicitly mark as unknown:

### Feedstock
- feedstock ID, crop/algal species, cultivar/strain, tissue/residue fraction and harvest campaign;
- wet mass, dry mass, moisture fraction, ash/volatile-solids fraction and particle size;
- measured elemental mass fractions for C, N, P, K, Ca, Mg and trace elements;
- source method, replicate count, uncertainty and sampling date.

### Process and liquid inputs
- process mode and ordered stages;
- initial and working reactor volume;
- water/leachate volume, wash count and liquid-to-solid ratio;
- solids loading, culture replacement/dilution rate, HRT and solids recycle fraction;
- temperature, pH setpoint, acid/base additions and their composition;
- inoculum identity/biomass, mixing and aeration/gas-flow conditions;
- inlet gas composition, pressure, temperature and humidity when gas balances are attempted.

### Measurement channels
- time-stamped DO, pH, temperature, gas composition/flow, liquid volume/level and sensor calibration;
- dissolved nutrient concentrations by species (NO3-N, NH4-N, PO4-P and ions);
- dissolved organic carbon (DOC), dissolved inorganic carbon (DIC), total organic carbon (TOC), total carbon (TC);
- effluent, wash, sampling, residual-solid and microbial-biomass quantities.

Missing primary inputs must remain missing. Never infer them from EC, pH, dry mass loss or a provider-derived efficiency column.

## 4. State vector and outputs

Minimum state vector:

x = [V_L, M_residue, M_microbe, M_residual, DOC, DIC, NO3, NH4, PO4, K, Ca, Mg, Fe, Mn, Zn, Cu, B, Mo, pH, T, DO, CO2_gas, O2_gas]

The exact species list may be extended, but units, phase, sign convention and reference volume must be explicit.

Required outputs:
- effluent volume and per-element concentration and mass;
- recovered mass by element and recovery fraction only where the feed/reagent/background inventories are known;
- residual solids and microbial biomass;
- DOC/TOC and inorganic carbon;
- CO2-C evolved and oxygen transfer/consumption only where gas-flow and measurement terms support them;
- water use, acid/base use and unresolved balance residuals;
- crop-feed suitability status, with separate organic-carbon/toxicity and mineral-composition gates.

## 5. Conservation equations

For element i:

M_i,in,residue + M_i,in,water + M_i,in,reagent =
M_i,effluent + M_i,residual solids + M_i,microbial + M_i,gas/loss + ΔM_i,reactor + ε_i

Effluent mass is:

M_i,effluent = C_i,effluent × V_effluent

Residue-derived recovery is only identifiable when reagent and background contributions are measured:

η_i,residue = (M_i,effluent - M_i,reagent - M_i,background) / M_i,in,residue

If any required term is unknown, output UNIDENTIFIABLE, not a guessed recovery fraction.

### Carbon

C_feed + C_other inputs =
C_CO2,out + C_DIC,effluent + C_DOC,effluent + C_microbial + C_residual + ΔC_reactor + ε_C

CO2-C requires a defensible gas-flow and gas-composition balance or a validated closed-system method. Headspace CO2 concentration alone is not a CO2 production rate.

### Nitrogen

N_feed + N_reagents =
N_NO3 + N_NH4 + N_organic,effluent + N_microbial + N_N2 + N_N2O + N_NH3 + N_residual + ΔN_reactor + ε_N

Nitric acid used for pH control adds nitrate nitrogen. Do not attribute nitrate in effluent to residue recovery unless the acid contribution is subtracted. Denitrification and ammonia volatilization are not zero by default.

### Oxygen transfer

OTR = kLa × V_L × (C*_O2 - C_O2,L)

For a well-mixed liquid without liquid inflow/outflow:

V_L × dC_O2,L/dt = OTR - OUR

Use measured kLa, temperature, pressure and oxygen saturation conditions. DO is a state; OTR/OUR are fluxes.

## 6. Process-mode contracts

### 6.1 Water leaching

Evidence-based starting envelope from NASA-TM-113078: 50 g dry residue/L water, 2-hour extraction, aeration during extraction, and five separate equal-volume washes. This is a source-specific protocol, not a universal optimum.

Outputs: leachate volume, per-element concentration/mass, DOC/TOC, residual solids, wash-water use. No biological mineralization is implied.

### 6.2 Aerobic mineralization CSTR

I-SAB reference envelope: nominal 8 L working volume (design range 6–12 L), 35°C, pH around 6.5 in the long wheat grow-out, solids feed 20 or 40 gDW/day in short runs, culture replacement 0.125 or 0.25 day⁻¹, optional solids recycle, measured kLa 0.007–0.014 s⁻¹ and 35-second mixing time under the reported test condition.

Dry-weight loss is not a valid stand-alone decomposition metric. Track ash-free/volatile solids, microbial biomass, dissolved mineral release and CO2-C separately.

### 6.3 Ash and acid reconstitution

Keep combustion energy, ash recovery, acid identity/concentration and acid volume as explicit inputs. The NASA comparison used 550°C combustion and 5% HNO3 reconstitution. Nitric acid adds nitrate; it also changes the N inventory and pH. Do not compare ash recovery with water leaching without element-specific denominators.

### 6.4 Anaerobic → yeast → nitrification train

Represent each vessel as a separate control volume with its own HRT, volume, feed and output. The reported potato-residue process used an 8 L anaerobic vessel, 2 L yeast vessel and 0.5 L nitrifier vessel, with different HRTs. Include VFA, ammonium, nitrate, yeast biomass and N-loss channels. Do not collapse stage-wise N conversions into a single recovery coefficient.

## 7. Organic-carbon conditioning and crop-feed gate

Leachate can carry soluble organic carbon. NASA crop-residue work reports reduced long-term crop performance when organic loading exceeded microbial degradation capacity. Therefore:
- DOC is a first-class state and feed-quality variable;
- conditioning capacity must be measured, not assigned a universal DOC threshold;
- raw leachate/effluent must pass a crop bioassay and nutrient-composition check before it enters the crop loop;
- microbial respiration, biofilm risk, phytotoxicity and oxygen demand remain explicit;
- mineral sufficiency does not imply crop-feed suitability.

## 8. Time-step and sensor rules

I-SAB reported kLa = 0.007–0.014 s⁻¹, corresponding to a characteristic transfer time τ = 1/kLa of approximately 71–143 seconds. A numerical design heuristic of Δt ≤ τ/10 gives approximately 7–14 seconds for resolving the gas-transfer transient. This is a solver-resolution heuristic, not a calibrated time step.

The described I-SAB logger sampled every 5 minutes; that cadence cannot resolve a 35-second mixing time or the full kLa transient. Use those records only for slower process-state reconstruction. The original kLa experiments are separate evidence.

## 9. Data-analysis and validation gates

- Keep process modes and crop feedstocks separate.
- Preserve experiment, reactor, batch, crop, treatment, replicate and time hierarchy.
- For TM-113078 Table 2, retain the reported mean, SD and n=3; do not invent replicate rows.
- For I-SAB Table 1, eight runs do not establish replicated factorial uncertainty; marginal effects are descriptive only.
- Compare source-reported values with recomputed quantities; record every mismatch.
- Use reactor/campaign/crop-level holdouts, not random rows.
- Report uncertainty, identifiability, missingness and balance residuals.
- If input inventories or output volumes are missing, mark the relevant recovery flux UNIDENTIFIABLE.

## 10. Promotion rules

- IMPLEMENTED: module code and contract exist.
- TESTED: unit, conservation, schema and failure-mode tests pass.
- CALIBRATED: parameters fitted against appropriate same-mode measurements with uncertainty and grouped holdout.
- VALIDATED: frozen module independently tested against a separate campaign/system.

RRM-01 remains ARCH_EXPLORE until prospective or independently accessible data support a complete mass balance. Published analogues and table transcriptions do not validate a closed-loop GAIAGENESIS system.
