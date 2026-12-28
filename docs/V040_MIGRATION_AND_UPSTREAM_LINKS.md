# v0.4.0 core migration and upstream link plan

The v0.4.0 source distribution was recovered and its SHA-256 verified against the generated checksum manifest. Local verification on the recovered source tree: 119 tests passed under Python 3.13.5. This is software verification only.

## Upstream submodule pins

The following upstreams are linked as independent Git submodules at immutable observed commits. Their source remains unmodified and outside the GAIAGENESIS package namespace.

| Component | Repository | Pinned commit | Integration status |
|---|---|---|---|
| SIMOC-ABM | https://github.com/overthesun/simoc-abm | d77f44f1f76e78de3d4686c34497288f1eadaa6b | LINKED; adapter/runtime admission pending |
| Tubular PBR | https://github.com/Leukwarmpotato/tubular-photobioreactor-model | df3bf78c35f82d0a36711d83884629fb146985c5 | LINKED; Julia runtime and model-domain mapping pending |
| FarmingPy | https://github.com/TwinYields/farmingpy | 28a1b679bb4a317ca988c49646e9919bba9d6809 | LINKED; APSIM/data mapping pending |
| OpenAlea.Core | https://github.com/openalea/core | 46c8fe91bf9c3262f7628954ea87cfd962af4d8b | LINKED; CeCILL-C and package selection review pending |
| Pomona | https://github.com/okyanu/pomona | 8b4d18ded78bf0969e06572e5b43ce504f164adf | LINKED; sensor-ingest scope only, adapter pending |
| Agronaut | https://github.com/Rekin226/Agronaut | 3879cfad125222185a0f2c20b409742a4aad1014 | LINKED; aquaponics/hydroponics design scope review pending |

SERENITY remains held because the candidate repository identity/access could not be verified. MAGMA remains blocked by its checked-in licence terms; it is not linked or vendored. BioSim remains reference-only.

A Git submodule link is not an integrated adapter. No external model is yet permitted to write directly into canonical shared state. Every adapter must translate native variables and units into the versioned runner contract, enforce sign conventions, preserve provenance, and pass integration tests before its status can advance beyond LINKED.

## Migration boundary

The recovered v0.4.0 source distribution is the canonical application baseline for this migration. Its existing package, scenarios, CLI, accounting models, evidence registry and tests are to be preserved. Chapter 15's adapter/orchestration framework is additive; it must not replace or silently reinterpret existing functionality.
