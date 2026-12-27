# Upstream due-diligence notes — initial pass

This is a source-discovery record, not legal advice and not final source admission. Repository-level licence metadata does not necessarily cover dependencies, data, model weights, binaries or related interfaces. No immutable upstream revisions have been pinned in this pass.

| Candidate | Source | Initial finding | Current decision |
|---|---|---|---|
| SERENITY | https://github.com/LuciePoulet/SERENITY | EU project SERENITY aims at modular greenhouse design methodology using modelling, simulation and optimization. Exact repository licence/runtime still unverified. | Pending |
| SIMOC-ABM | https://github.com/overthesun/simoc-abm | Python ABM; checked-in GPL-3.0 licence and package metadata. | Pending GPL review |
| Tubular PBR model | https://github.com/Leukwarmpotato/tubular-photobioreactor-model | Julia model for *Dunaliella salina* in a tubular CSTR-PFR loop; MIT licence; 606-state method-of-lines model described upstream. | Pending applicability/reproducibility |
| MAGMA | https://github.com/xav1002/MAGMA | Checked-in licence says use/deployment is not allowed without MathWorks consent. | **Blocked** |
| FarmingPy | https://github.com/TwinYields/farmingpy | Python smart-farming library, APSIM/EO/ISOBUS integration and pedotransfer functions; MIT licence. Not a generic crop-physiology engine. | Pending scope/runtime review |
| OpenAlea.Core | https://github.com/openalea/core | CeCILL-C; OpenAlea documentation notes other packages may carry different licences. | Pending package-specific review |
| Pomona | https://github.com/okyanu/pomona | Apache-2.0 repository; sensor ingest/quality checks and suggestion-only support; README says software-only, no bench tests/field data. | Pending; not a crop simulator |
| Agronaut | https://github.com/Rekin226/Agronaut | MIT; Python >=3.11; deterministic aquaponics/hydroponics design and agronomy agent. | Pending scope/patent/data review |
| BioSim | Not selected | Chapter 15 reference-design only. | Reference only |

## Research sources
- EU CORDIS SERENITY project description: https://cordis.europa.eu/project/id/101067017
- SERENITY repository identified in ELGRA abstract: https://www.elgra.org/wp-content/uploads/2024/11/ELGRA-2024-Abstract_Book_-12.09.24.pdf
- SIMOC official download/licensing description: https://simoc.space/simoc/download/
- SIMOC-ABM source and GPL-3.0: https://github.com/overthesun/simoc-abm
- Tubular PBR model source and model description: https://github.com/Leukwarmpotato/tubular-photobioreactor-model
- FarmingPy source: https://github.com/TwinYields/farmingpy
- OpenAlea licence guidance: https://openalea.readthedocs.io/en/latest/license.html
- MAGMA source and restrictive checked-in licence: https://github.com/xav1002/MAGMA
- Pomona source and project scope: https://github.com/okyanu/pomona
- Agronaut source and MIT licence: https://github.com/Rekin226/Agronaut

## Admission still required
For every candidate to be executed: pin immutable commit/release; checksum exact licence file; inspect transitive dependencies, model/data licences and binaries; document supported OS/runtime and build; execute a reproducible upstream smoke test; define native-to-canonical unit mappings; write adapter contract and tests; and record a task receipt. For MAGMA, explicit rights-holder permission is a prerequisite.
