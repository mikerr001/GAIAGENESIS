# GG-0036 — SIMOC runtime integration verified

**Status:** IMPLEMENTED / TESTED (pinned upstream runtime smoke).

GitHub Actions checked out all six direct upstream submodules at their exact pinned commits, installed the SIMOC-ABM package from the pinned submodule, and ran a two-step simulation through `ProcessAdapter` and the GAIAGENESIS SIMOC JSON runner. The adapter returned a valid contract result with the expected run ID, engine name and upstream revision; it correctly marked the short run as `partial`.

This verifies the subprocess and native API path against the pinned SIMOC runtime. It does not establish GAIAGENESIS biological validity, scenario applicability, variable mapping or GPL-3.0 redistribution clearance. Provenance remains `pending_admission`.
