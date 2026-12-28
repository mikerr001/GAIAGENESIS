# Biological Coupling, Multiphysics and Scientific Evidence Contract v0.1

Status: IMPLEMENTED / TESTED in software where noted; CALIBRATED and VALIDATED are not claimed.

This contract defines the next three domain capabilities without confusing software execution with scientific credibility.

## 1. Biological exchange and canonical accounting

### 1.1 Architecture

The biological exchange layer is an evidence-aware process ledger above the canonical state vector. It accepts:
- one declared initial state vector with C, N, P, O and H2O elemental mass pools;
- a duration and time unit;
- one or more named organism/process records;
- explicit positive-direction source-to-destination fluxes for each resource;
- evidence class and optional source-registry reference for every process;
- optional model ID and pinned model revision that generated the rates.

The process record distinguishes organism identity (organism_id, taxon) from the process (algae_photosynthesis, crop_photosynthesis, respiration, nutrient_uptake, harvest, biomass_transfer, water_transfer, gas_exchange, other). A process may be attached to an upstream model run, but the exchange layer does not infer missing rates.

### 1.2 Canonical flux rules

Every flux must declare:
- globally unique flux_id;
- resource ID from C/N/P/O/H2O;
- source pool and destination pool (one may be external, never both);
- non-negative rate and explicit mass/time unit;
- process ID;
- evidence class and source ID where required.

The accounting engine checks pool existence, resource identity, dimensional compatibility, pool overdraw and conservation residuals. External exchanges are explicit. A flux may be a constant declared rate or a sampled rate series. Sampled rates use a zero-order hold from each timestamp to the next, must exactly cover the study interval, use one consistent mass/time unit and are integrated to a mean interval rate for the inventory ledger. Extrapolation beyond supplied samples is rejected. The raw series and integrated mass are retained in the receipt.

### 1.3 What this does not calculate

It does not calculate organism growth, photosynthetic fixation, respiration, nutrient uptake, crop demand, transpiration, carbonate speciation, gas-liquid transfer or microbial mineralisation. No quotas, stoichiometric ratios, photosynthetic quotients or biological rates are silently supplied. Organism identity is metadata, not a hidden coefficient lookup.

A successful elemental conservation audit establishes bookkeeping consistency only. It does not establish biological feasibility, growth, yield, gas balance, food safety or life-support capability.

### 1.4 Time coupling

Native model outputs remain in their native time bases. A coupling rate must be supplied with an explicit time unit and declared aggregation interval. The current fixed-rate exchange ledger applies a constant rate over its declared interval; it is not yet a solver-to-solver co-simulation engine.

Future multi-rate coupling must:
1. preserve each solver's native integration clock;
2. define state exchange variables and interpolation/hold semantics;
3. specify synchronization barriers and conservation corrections;
4. bound interpolation error and reject extrapolation beyond available data;
5. retain raw trajectories and all resampling transformations in the run receipt.

The integer-tick MultiRatePlan is a deterministic schedule skeleton, not a model executor. The rate aggregation utility integrates piecewise-constant flux samples across a declared interval; it does not interpolate solver states or execute native solvers.

## 2. Multiphysics model boundary

### 2.1 Implemented thermal screening model

GAIAGENESIS_THERMAL_RC_V1 is a single-zone lumped thermal resistance-capacitance model:

C_th dT/dt = UA (T_ambient - T) + Q_internal + Q_HVAC

Inputs are explicitly declared in SI units:
- thermal capacitance, J/K;
- envelope conductance, W/K;
- internal and HVAC heat rates, W;
- initial and ambient temperatures, °C;
- duration and timestep, s.

The current implementation uses explicit Euler integration and rejects timesteps beyond the monotonic linear stability bound dt <= C_th / UA (when UA is positive). It records the temperature trajectory and an energy-balance residual.

The model is IMPLEMENTED, ARCH_EXPLORE, and NOT_ASSESSED. It requires user-supplied parameters and evidence. It is not a multi-zone greenhouse model, radiation solver, moisture/evapotranspiration model, airflow solver, pressure-vessel calculation, structural solver, CFD or FEA.

### 2.2 Static fluid and deployment screening

The registered engineering screening adapter includes three SI-based calculations:
- hydrostatic gauge and absolute pressure from depth, fluid density, gravity and atmospheric pressure;
- Archimedean buoyancy and static net vertical force from displaced volume, fluid density, system mass and gravity;
- steady single-pipe Darcy-Weisbach major/minor pressure loss using user-supplied friction and minor-loss coefficients.

These are first-principles screening equations, not structural or safety solvers. They do not model pressure-vessel collapse, buckling, tether/anchor loading, stability moments, pump curves, pipe networks, transients, cavitation or two-phase flow.

### 2.3 Specialist solver adapter contract

Future thermal, fluid, structural and optical models must be separate registered adapters. Each adapter must declare:
- source repository, exact revision and licence;
- executable/runtime requirements;
- parameter schema and SI boundary;
- geometry and mesh input contract;
- native solver units and time basis;
- boundary conditions and initial conditions;
- convergence criteria and solver diagnostics;
- output schema, hashes and raw artifact retention;
- supported scenario domains and explicit exclusions.

A mesh import check is not a mesh quality check. A successful solver process exit is not convergence evidence. A converged numerical solution is not validation against physical measurements.

### 2.4 Required next integrations

- Thermal: add time-varying boundary forcing, envelope layer properties, radiative exchange and zone coupling only when each equation and parameter source is documented.
- Fluid: choose a maintained, compatible solver and define geometry/mesh, fluid properties, boundary conditions and pressure/flow outputs.
- Structural: select an appropriate solver and define material allowables, loads, supports, contact and buckling criteria.
- Optical: use wavelength-resolved transmittance/attenuation and validated geometry/incident irradiance data.
- Energy: couple electrical generation, storage and loads with explicit conversion efficiency and state-of-charge equations.

No solver is promoted into a safety-critical design workflow without specialist review.

## 3. Scientific calibration and validation

### 3.1 Dataset roles

Every prediction-evidence record binds:
- model ID and exact model revision;
- dataset ID and registered source ID;
- role CALIBRATION or VALIDATION;
- variable ID, unit and observation records;
- observed and predicted values at explicit times.

A validation dataset ID must be distinct from every declared calibration dataset ID. This software check does not detect leakage through shared sites, specimens, temporal windows, preprocessing, or correlated measurements; those require human review and a documented split strategy.

### 3.2 Metrics

Per variable, the evaluation computes:
- sample count;
- mean bias;
- mean absolute error (MAE);
- root mean squared error (RMSE);
- RMSE normalized by observed range where defined;
- coefficient of determination where defined.

Metrics are reported with units and dataset provenance. They are not a probability distribution, uncertainty interval, causal test or automatic pass/fail decision.

### 3.3 Acceptance gate

The validation gate accepts user-declared minimum sample counts and maximum MAE/RMSE limits. It returns a criteria outcome and reviewer decision state. Even an approved threshold check returns VALIDATION_CRITERIA_MET_REVIEWER_APPROVED_PENDING_RELEASE_AUTHORITY; it does not assign VALIDATED maturity.

A defensible validation dossier additionally needs:
- model purpose and intended-use domain;
- independent data collection and split protocol;
- data quality, calibration traceability and measurement uncertainty;
- parameter estimation and identifiability report;
- residual analysis and bias by regime;
- sensitivity and uncertainty propagation;
- domain applicability and extrapolation limits;
- independent technical review and signed release decision.

### 3.4 Maturity labels

- IMPLEMENTED: the software capability exists.
- TESTED: software behaviour has automated or documented tests.
- CALIBRATED: parameters have been estimated against an identified calibration dataset using a documented method.
- VALIDATED: independent evidence and domain-competent review support the stated intended use.

No code path automatically promotes a model's maturity because a test or metric passed.

## 4. Reproducible study receipts

Project study receipts must preserve:
- exact project design revision and scenario snapshots;
- selected model IDs, source revisions, request/result payloads and hashes;
- biological exchange input, process metadata, fluxes, source registry and result hash;
- thermal model parameters, forcing and complete trajectory;
- validation dataset/source references, split role, metrics, criteria and review decision;
- software version, execution profile, maturity and limitations.

Large datasets and native solver artifacts may remain content-addressed workspace files, but receipts must preserve hashes, relative references and a completeness manifest. Missing files must be reported, never silently substituted.

## 5. Release boundary

The software capabilities in this contract are engineering and evidence-management foundations. They do not establish a validated algae–crop ecosystem, a working underwater farm, Kenyan ASAL crop performance, safe pressure containment, a complete thermal/fluid/structural simulation, or human life support. Those claims require domain-specific measured datasets, calibrated models, independent validation and qualified review.
