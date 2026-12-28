# GG-0031 — Package schema resources and CI failure correction

**Status:** IMPLEMENTED; CI rerun pending.

The first full CI run for the migrated scenario/CLI layer exposed a packaging defect: validators resolve schemas relative to the installed package, but the schemas were initially committed only under the repository-root `schemas/` directory. Added package-local schema copies under `src/gaiagenesis/schemas/`, matching the package-data declaration. This is a real failure found by CI, not hidden or waived.
