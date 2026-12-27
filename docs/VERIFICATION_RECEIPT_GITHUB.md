# GitHub verification receipt — GAIAGENESIS core and PBR source

- Ubuntu / Python 3.12: **145 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Windows / Python 3.12: **145 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Seven direct source submodules cloned at their exact pinned commits: passed.
- Preserved PBR Digital Biosphere regression suite: **95 passed**.
- SIMOC-ABM pinned runtime executed through the GAIAGENESIS subprocess adapter: passed; two-step smoke returned a valid partial result.
- PBR-02 pinned runtime executed through the GAIAGENESIS subprocess adapter: passed; synthetic smoke returned 11 rows.
- Canonical C/N/P/H2O state vector, explicit algae-to-crop resource transfer paths and per-resource conservation audits: passed all tests on both platforms.

SIMOC uses an upstream 1h preset only as a runtime fixture. PBR-02 uses an explicitly synthetic configuration. Neither is a GAIAGENESIS validated scenario. SIMOC GPL-3.0 redistribution admission remains pending; the internal PBR repository has no LICENSE file at the pinned revision.

No biological kinetics, calibration, field performance or engineering validation is claimed.
