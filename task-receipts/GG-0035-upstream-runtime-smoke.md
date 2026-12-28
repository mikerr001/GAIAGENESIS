# GG-0035 — Pinned upstream checkout and SIMOC runtime smoke

**Status:** IMPLEMENTED; upstream workflow result pending.

Added a dedicated GitHub Actions workflow that recursively-independent-checks out the six direct pinned submodules, verifies each is initialized at its recorded commit, installs the pinned SIMOC-ABM Python package and runs a two-step SIMOC preset smoke through the GAIAGENESIS subprocess adapter.

The SIMOC preset is used only to test the upstream package/API boundary. It is not treated as a GAIAGENESIS underwater or Kenyan ASAL scenario, and it does not validate algal/crop performance. The workflow does not clear GPL-3.0 redistribution obligations or change upstream admission status.
