# GG-0038 — Existing PBR model engine linked for migration

**Status:** LINKED; PBR-02 adapter IMPLEMENTED; real runtime smoke pending.

The prior PBR Digital Biosphere repository is now pinned as tools/pbr-digital-biosphere at commit 465946b5557d85f452b0ee6b60eca6a35c85562d. Its pbrbiosphere package remains unmodified and isolated. The previous src/gaiagenesis namespace is not loaded because it would conflict with the new canonical package.

Added a PBR-02 JSON subprocess adapter with explicit parameter, state, environment and solver inputs; a synthetic software fixture; and contract tests. The adapter reports NOT_ASSESSED and documents that PBR-02 alone lacks gas headspace/kLa, crop growth and habitat coupling.

The source repository has no LICENSE file at the pinned revision; treat as internal source only unless rights are clarified.
