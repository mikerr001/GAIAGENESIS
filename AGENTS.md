# Repository agent and contributor rules

1. Read `spec/MASTER_SPEC.md`, `docs/MONOREPO_POLICY.md` and the relevant module contract before changing architecture.
2. Preserve the rule: monorepo as container, not code-level fusion.
3. Never modify upstream source under `tools/<tool>/` as if it were GAIAGENESIS-owned code. Record patches separately and justify them.
4. Every executable external tool requires an adapter, source admission record, runtime declaration, licence review and contract tests.
5. The canonical shared state vector, clock, units and flux sign conventions belong to `src/gaiagenesis/`, never to an adapter.
6. Mark every module and output with exactly one applicable maturity label: IMPLEMENTED, TESTED, CALIBRATED or VALIDATED. Do not promote status without evidence.
7. ARCH_EXPLORE is an execution/fidelity profile. It is not a validation status.
8. Synthetic fixtures must be visibly labelled. No biological or engineering claims from software tests.
9. Do not add upstream source, binary assets, datasets or model parameters without provenance and licence review.
10. Each task must finish with tests, a task receipt, changed-file summary, limitations and next gate.
