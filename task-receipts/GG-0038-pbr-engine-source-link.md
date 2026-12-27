# GG-0038 — Existing PBR model engine linked for migration

**Status:** LINKED; PBR-02 adapter IMPLEMENTED / TESTED.

The prior PBR Digital Biosphere repository is pinned as tools/pbr-digital-biosphere at commit 465946b5557d85f452b0ee6b60eca6a35c85562d. Its pbrbiosphere package remains unmodified and isolated. The previous src/gaiagenesis namespace is not loaded because it would conflict with the new canonical package.

The PBR-02 JSON subprocess adapter requires explicit parameter, state, environment and solver inputs. GitHub Actions passed 95 tests from the preserved PBR engine suite and executed the adapter against the pinned source runtime; the synthetic smoke returned 11 rows. The model is marked ARCH_EXPLORE / NOT_ASSESSED.

The source repository has no LICENSE file at the pinned revision; treat as internal source only unless rights are clarified.
