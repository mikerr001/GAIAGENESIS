# GitHub verification receipt — GAIAGENESIS core and PBR source

- Ubuntu / Python 3.12: **151 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Windows / Python 3.12: **151 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Seven direct source submodules cloned at their exact pinned commits: passed.
- Preserved PBR Digital Biosphere regression suite: **95 passed**.
- SIMOC-ABM pinned runtime executed through the GAIAGENESIS subprocess adapter: passed; two-step smoke returned a valid partial result.
- PBR-02 pinned runtime executed through the GAIAGENESIS subprocess adapter: passed; synthetic smoke returned 11 rows and a canonical C/N/P/O/H2O state snapshot.
- PBR-02/PBR-04 coupled reactor executed through its GAIAGENESIS subprocess adapter: passed; synthetic smoke returned 11 rows and a canonical state snapshot including headspace O2.
- Canonical C/N/P/O/H2O state vector, native-unit snapshot conversion and algae-to-crop transfer accounting: passed.

SIMOC uses an upstream 1h preset only as a runtime fixture. PBR adapters use explicitly synthetic configurations. These are runtime/interface checks, not validated scenarios. SIMOC GPL-3.0 redistribution admission remains pending; the internal PBR repository has no LICENSE file at the pinned revision.

No biological kinetics, calibration, field performance or engineering validation is claimed.
