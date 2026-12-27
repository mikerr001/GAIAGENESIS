# PBR-02 adapter

**Status:** IMPLEMENTED; fake-runner contract tests added; pinned-source runtime smoke pending.

This adapter invokes the internal PBR Digital Biosphere source submodule in a separate process. It requires a complete explicit configuration (duration, sample count, initial state, environment, every PBR-02 parameter and solver settings); it does not silently use the model's demonstration defaults.

Run from the repository root:

    python adapters/pbr02/runner.py < request.json > result.json

The adapter exposes the reduced well-mixed PBR-02 culture model only. It does not execute PBR-04 geometry/optics/gas transfer/thermal coupling, crop growth, habitat balances or circadian dynamics. The model output is marked ARCH_EXPLORE / NOT_ASSESSED; a successful software run is not biological validation.

The source is pinned under tools/pbr-digital-biosphere at commit 465946b5557d85f452b0ee6b60eca6a35c85562d. The prior repository has no LICENSE file at that revision; treat it as internal source and do not infer third-party redistribution rights.
