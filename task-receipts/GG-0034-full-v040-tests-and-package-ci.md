# GG-0034 — Restore full v0.4.0 regression suite and strengthen package CI

**Status:** IMPLEMENTED; expanded CI run pending.

Restored the complete original v0.4.0 test modules and example fixtures, expanded network and reaction tests, and corrected issues revealed by the first full-suite run: endpoint type validation, evidence-source diagnostics, flux-dimension error reporting, multi-rate restart alignment and CLI bounds-file errors.

The migrated branch then passed **129 tests** on GitHub Actions under Ubuntu/Python 3.12.16. This is the branch's verified test count, distinct from the recovered archive's 119-test result.

Expanded CI to run on Ubuntu and Windows, build wheel and sdist, and install the wheel into a clean virtual environment for schema and CLI smoke tests. These new checks must pass before calling package parity complete.
