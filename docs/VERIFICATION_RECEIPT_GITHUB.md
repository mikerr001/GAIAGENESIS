# GitHub verification receipt — GAIAGENESIS core and coupling

- Ubuntu / Python 3.12: **142 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Windows / Python 3.12: **142 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Six direct upstream submodules cloned at their exact pinned commits: passed.
- SIMOC-ABM pinned runtime executed through the GAIAGENESIS subprocess adapter: passed; two-step smoke returned a valid partial result with expected run ID, engine and upstream revision.
- Canonical C/N/P/H2O state vector, explicit algae-to-crop resource transfer paths and per-resource conservation audits: passed all tests on both platforms.

The SIMOC runtime smoke uses the upstream 1h preset only to test the adapter/runtime boundary. It is not a GAIAGENESIS scenario and does not establish biological performance. GPL-3.0 redistribution admission and canonical-variable mapping remain pending.

The core remains generic accounting/timekeeping. No biological kinetics, calibration, field performance or engineering validation is claimed.
