# GG-0039 — PBR-02 runtime and regression verification

**Status:** TESTED.

The upstream workflow:
- checked out all seven pinned source submodules at exact revisions;
- installed the optional NumPy/SciPy/pandas/Matplotlib runtime;
- passed 95 tests from the PBR Digital Biosphere submodule (excluding its legacy GAIAGENESIS package tests, which conflict with the new canonical package);
- ran SIMOC-ABM through its isolated adapter;
- ran the PBR-02 reduced culture model through the new GAIAGENESIS adapter and returned 11 time-series rows with source revision provenance.

This is software/runtime verification only. The PBR-02 parameter set is synthetic and evidence status remains NOT_ASSESSED. The source repository has no LICENSE file at the pinned revision.
