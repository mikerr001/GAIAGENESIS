# GitHub verification receipt — GAIAGENESIS core and coupling

- Previous baseline on Ubuntu / Python 3.12: 129 passed; wheel/sdist build and clean wheel install passed.
- Previous baseline on Windows / Python 3.12: 129 passed; wheel/sdist build and clean wheel install passed.
- Six direct upstream submodules cloned at their exact pinned commits: passed.
- SIMOC-ABM pinned runtime executed through the GAIAGENESIS subprocess adapter: passed; two-step smoke returned a valid partial result.
- Canonical C/N/P/H2O state vector and explicit algae-to-crop transfer layer added after that baseline; its CI run is pending.

The SIMOC runtime smoke uses the upstream 1h preset only to test the adapter/runtime boundary. It is not a GAIAGENESIS scenario and does not establish biological performance. GPL-3.0 redistribution admission and canonical-variable mapping remain pending.

The core remains generic accounting/timekeeping. No biological kinetics, calibration, field performance or engineering validation is claimed.
