# GitHub verification receipt — migrated v0.4.0 core

- Branch: `feature/chapter-15-monorepo-foundation`
- Commit at receipt creation: `c487e45f09579b44722f99d92bffed5e16329a3b`
- GitHub Actions: successful on Ubuntu / Python 3.12.16.
- Regression suite: **129 passed**.
- Root JSON schemas: Draft 2020-12 schema checks passed.
- Upstream register presence check: passed.
- Earlier recovered source archive: SHA-256 matched its manifest; original package suite passed 119 tests on Python 3.13.5.

The CI workflow is being expanded to test Windows and to build/install wheel and sdist artifacts in a clean virtual environment. Those new matrix/package checks are pending the next workflow run. No upstream runtime integration or biological/engineering validation is implied by these software tests.
