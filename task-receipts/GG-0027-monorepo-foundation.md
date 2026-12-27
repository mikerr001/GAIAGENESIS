# GG-0027 — Chapter 15 monorepo foundation

**Status:** IMPLEMENTED — repository architecture scaffold and adapter transport contract.
**Branch:** `feature/chapter-15-monorepo-foundation`
**Execution profile:** ARCH_EXPLORE.

## Scope completed
- Dedicated GAIAGENESIS repository and feature branch.
- Chapter 15 monorepo ownership/isolation policy and contributor governance.
- Canonical core ownership boundaries for shared state, timing, coupling and orchestration.
- Versioned JSON request/result schemas.
- Strict Python envelope validation for adapter requests and results.
- Fail-closed subprocess runner using JSON stdin/stdout, no shell, timeout, exit-code, JSON and run-ID checks.
- Unit tests authored for request/result validation and subprocess success/failure paths; an isolated local scratch harness exercising these paths passed 7 tests.
- Upstream admission register for all Chapter 15 candidate projects.
- Initial due-diligence record for SERENITY, SIMOC-ABM, Tubular PBR Model, MAGMA, FarmingPy, OpenAlea, Pomona and Agronaut.
- MAGMA explicitly blocked pending rights-holder permission.
- BioSim explicitly reference-only.
- CI workflow configured to install the package, run pytest and parse contract schemas.

## Not completed
- Full import of the 0.4.0.dev0 core package snapshot.
- Exact licence-file checksums and complete dependency inventories are not yet recorded for all upstreams.
- Upstream source clones/submodules or container images.
- Executable upstream-specific adapters and native unit mappings.
- Cross-model coupling tests and integrated multi-tool runs.
- Scientific calibration or biological/engineering validation.

## Verification
Tests are committed and configured for GitHub Actions. A local scratch harness for the adapter envelope/process behavior passed 7 tests; the remote GitHub Actions workflow has not reported a run yet. No upstream model execution or scientific validation is claimed.

## Next gates
1. Confirm CI passes on this branch.
2. Import and test the 0.4.0.dev0 core snapshot without breaking the new adapter boundary.
3. Pin immutable upstream revisions and licence checksums.
4. Resolve licence/scope decisions; MAGMA remains blocked unless explicit permission is obtained.
5. Admit one upstream tool at a time, then implement native adapters and contract tests.
6. Implement the canonical shared-state vector, clock, flux conventions and conservation ledger.
