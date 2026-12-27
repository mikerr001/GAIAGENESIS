# Upstream integration plan and current disposition

**Policy:** keep each upstream project unmodified and independently versioned. A pinned submodule establishes source identity only. It does not confer legal clearance, prove a reproducible runtime, or count as a completed adapter.

| Candidate | Submodule | Scientific/software role | Decision now | Next admission gate |
|---|---|---|---|---|
| SIMOC-ABM | `tools/simoc-abm` | Python agent-based habitat model | Wrapper implemented; upstream pending admission | Verify isolated install/runtime against pinned source; review GPL-3.0 redistribution obligations; define explicit GAIAGENESIS configuration and output mapping |
| Tubular PBR | `tools/tubular-photobioreactor-model` | Julia CSTR-PFR model for *Dunaliella salina* | Linked; adapter not implemented | Upstream script currently runs a large solve and sensitivity plots at top level; no callable parameterized API. Do not import/include it in-process. Establish an isolated headless execution interface or obtain a modular upstream API first |
| FarmingPy | `tools/farmingpy` | Precision-agriculture data and APSIM integration | Linked; adapter pending | Select the specific APSIM/data workflows useful to scenario boundary inputs; do not treat it as a generic crop physiology model |
| OpenAlea.Core | `tools/openalea-core` | Framework/runtime for plant architecture modelling | Linked; model package not selected | Select one specific model package (e.g. ADEL or CNWGrass) and inspect its own revision, licence, units, species and input/output contract; OpenAlea.Core alone is not a crop model |
| Pomona | `tools/pomona` | Sensor ingest, quality checks and agronomy suggestions | Linked; adapter pending | Keep suggestion-only and read-only; validate sensor schema, quality flags, hardware and dataset provenance before connection |
| Agronaut | `tools/agronaut` | Aquaponics/hydroponics calculator and agronomy agent | Linked; adapter pending | Isolate deterministic calculator functions and test dimensional/unit semantics; do not treat it as dynamic ecosystem simulation |
| SERENITY | none | Design-time greenhouse synthesis / optimization candidate | Hold | Verify exact repository identity/access, licence, revision and runnable interface |
| MAGMA | none | MATLAB microbial/algal growth application | Blocked | Do not clone, redistribute, package or execute without required written authorization |
| BioSim | none | Conceptual/reference material | Reference-only | No executable dependency planned |

## Pinned source commits

- SIMOC-ABM: `d77f44f1f76e78de3d4686c34497288f1eadaa6b`
- Tubular PBR: `df3bf78c35f82d0a36711d83884629fb146985c5`
- FarmingPy: `28a1b679bb4a317ca988c49646e9919bba9d6809`
- OpenAlea.Core: `46c8fe91bf9c3262f7628954ea87cfd962af4d8b`
- Pomona: `8b4d18ded78bf0969e06572e5b43ce504f164adf`
- Agronaut: `3879cfad125222185a0f2c20b409742a4aad1014`

## Integration order

1. Finish package migration parity and green CI.
2. Complete SIMOC upstream runtime smoke test in an isolated environment and record all dependency/licence evidence. Keep it an external ABM result, not a substitute for GAIAGENESIS biological kinetics.
3. Build the GAIAGENESIS-owned algae/crop coupling and conservation contracts independently.
4. Select a plant process model from OpenAlea only after species and variable mapping are specified.
5. Add tubular PBR only as a species/geometry-specific reactor component once its API can be called headlessly and the *Dunaliella salina* applicability boundary is explicit.
6. Integrate sensor/data tools as read-only evidence inputs, not biological solvers.
7. Run coupled integration tests only after all native units, sign conventions, time bases, provenance and transfer ownership are mapped.

No candidate should be integrated merely to increase the number of folders or submodules. Prioritize a small number of working, evidence-bearing connections.
