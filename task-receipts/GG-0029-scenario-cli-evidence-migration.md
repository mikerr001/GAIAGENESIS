# GG-0029 — Scenario, evidence, orchestration and CLI migration

**Status:** IMPLEMENTED / TESTED (first-slice scope)

Migrated the v0.4 scenario schema validation, source registry validation, provenance compatibility exports, deterministic reference runner, report writer and CLI entry point. Restored the underwater and Kenyan ASAL synthetic scenario fixtures and CLI/scenario regression tests.

The runner still executes only generic inventory accounting. The scenario labels and boundary values are synthetic software fixtures; they are not real-world environmental inputs. The reaction-extent and multi-inventory network commands are accounting utilities, not process kinetics.

Remaining work: port the complete original v0.4 regression suite and all examples/results, verify wheel/sdist, check import and runtime compatibility, and run remote CI. No biological or engineering validation is claimed.
