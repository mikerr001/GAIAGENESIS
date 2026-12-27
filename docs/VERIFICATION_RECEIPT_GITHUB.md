# GitHub verification receipt — v0.4.0 migration

- Branch: `feature/chapter-15-monorepo-foundation`
- Ubuntu / Python 3.12: **129 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Windows / Python 3.12: **129 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Six direct upstream submodules cloned and checked out at their exact pinned commits: passed.
- SIMOC-ABM package installed from the pinned submodule and executed through the GAIAGENESIS subprocess adapter: passed; two simulation steps returned a valid partial result with expected run ID, engine and upstream revision.

The SIMOC runtime smoke uses the upstream `1h` preset only to test the adapter/runtime boundary. It is not a GAIAGENESIS underwater or Kenyan ASAL scenario and does not establish biological performance. GPL-3.0 redistribution admission and canonical-variable mapping remain pending.

The core remains generic accounting/timekeeping and does not claim coupled biological kinetics, calibrated parameters, field performance or engineering validation.
