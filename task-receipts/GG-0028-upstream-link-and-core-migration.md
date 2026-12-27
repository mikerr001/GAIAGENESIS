# GG-0028 — Upstream links and first core migration

**Status:** IMPLEMENTED / TESTED (limited scope)

- Recovered the v0.4.0.dev0 source archive and verified its SHA-256 against the checksum manifest.
- The recovered source tree passed 119 tests locally on Python 3.13.5.
- Added six immutable upstream submodule links: SIMOC-ABM, Tubular PBR, FarmingPy, OpenAlea.Core, Pomona and Agronaut.
- Preserved MAGMA as blocked, SERENITY as identity/access hold, and BioSim as reference-only.
- Migrated the initial core accounting/timekeeping slice and restored package metadata and regression tests.
- Added stoichiometric reaction-extent accounting with explicit mass-closure diagnostics.

**Not complete:** the full CLI/scenario/reporting/evidence-registry migration, all original tests and artifacts, and all upstream adapters. A submodule link is not an adapter integration. No biological/engineering validation is claimed.
