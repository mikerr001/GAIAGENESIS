# Contributing

## Before implementation
- Read `AGENTS.md`, `spec/MASTER_SPEC.md` and `docs/MONOREPO_POLICY.md`.
- Identify the owning module and its contract.
- State whether the work is implemented, tested, calibrated or validated; provide evidence for the label.

## External model admission
Do not clone or vendor an external project until its canonical upstream URL, exact revision, licence text, language/runtime, dependencies, maintenance status and redistribution conditions have been checked. Add a record to `spec/upstream-register.yaml` and `evidence/upstream-admission/`. A directory or adapter template is not an integration.

## Changes
- Keep adapters thin and deterministic.
- Keep physical state and flux accounting in GAIAGENESIS core.
- Add contract and failure-path tests.
- Preserve provenance and units.
- Never silently substitute missing values or relabel synthetic data as measured.

## Verification
Run the core test suite and relevant contract tests. State the Python version and environment. Do not describe software tests as biological, engineering or field validation.
