# GitHub verification receipt — v0.4.0 migration

- Branch: `feature/chapter-15-monorepo-foundation`
- Core migration and package verification on Ubuntu / Python 3.12: **129 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Core migration and package verification on Windows / Python 3.12: **129 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Six direct upstream submodules cloned and checked out at their pinned revisions: passed.
- SIMOC-ABM runtime installed at the pinned revision and executed through the GAIAGENESIS subprocess adapter: passed; two simulation steps returned a valid partial result.

The SIMOC runtime smoke uses the upstream `1h` preset only to test the adapter/runtime boundary. It is not a GAIAGENESIS underwater or Kenyan ASAL scenario and does not establish biological performance. GPL-3.0 redistribution admission and canonical-variable mapping remain pending.

The core remains generic accounting/timekeeping and does not claim coupled biological kinetics, calibrated parameters, field performance or engineering validation.
