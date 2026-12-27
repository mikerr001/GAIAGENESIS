# GitHub verification receipt — GAIAGENESIS core and PBR source

- Ubuntu / Python 3.12: **164 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Windows / Python 3.12: **164 passed**; wheel and sdist built; clean wheel installation, packaged schema validation and CLI smoke passed.
- Eight direct source submodules cloned at their exact pinned commits: passed.
- Preserved PBR Digital Biosphere regression suite: **95 passed**.
- SIMOC-ABM pinned runtime executed through the GAIAGENESIS subprocess adapter: passed.
- PBR-02 pinned runtime adapter: passed; 11 rows and canonical C/N/P/O/H2O snapshot.
- PBR-02/PBR-04 coupled reactor adapter: passed; 11 rows and canonical snapshot including headspace O2.
- PBR-03 Synechococcus circadian phase adapter: passed; 73 rows.
- PBR-05 read-only supervisory adapter: passed; synthetic decision NORMAL, no actuator commands.
- PBR-06 habitat inventory adapter: passed; 11 rows and canonical C/N/P/O/H2O snapshot.
- Canonical C/N/P/O/H2O state vector, PBR native-unit snapshot conversion and algae-to-crop transfer accounting: passed.

All adapter fixtures are synthetic or upstream demonstration inputs. These are runtime/interface checks, not validated scenarios. SIMOC GPL-3.0 redistribution admission remains pending; the internal PBR repository has no LICENSE file at the pinned revision.

No biological kinetics, calibration, field performance or engineering validation is claimed.

- CNW-Grass ADEL-Wheat adapter contract tests: passed; separate optional conda runtime smoke pending.
