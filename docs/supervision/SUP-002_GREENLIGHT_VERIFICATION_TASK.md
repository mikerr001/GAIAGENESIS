# SUP-002 — GreenLight adapter release-gate verification

**Priority:** P0  
**Owner:** Integration agent (one owner only)  
**Supervisor:** GAIAGENESIS project lead  
**Target branch:** `feature/chapter-15-monorepo-foundation`  
**Base:** resolve and record the current branch HEAD before making changes  
**Scope:** verification and evidence only; no scientific output mapping is authorised.

## Objective

Establish whether the GreenLight adapter is reproducible and CI-clean at a single exact commit, while preserving its current native-output-only status. This ticket does not authorise calibration, validation, or mapping GreenLight outputs into canonical C/N/P/O/H2O fluxes.

## Allowed paths

- `adapters/greenlight/**`
- `tests/**greenlight**` and narrowly scoped adapter contract tests
- `configs/greenlight/**`
- `docs/**greenlight**`
- `docs/supervision/**` for the verification receipt only

Do not modify canonical state schemas, shared ledger code, global Python constraints, unrelated adapters, submodule pins, or model maturity labels.

## Required procedure

1. Record full base SHA, submodule SHA, GreenLight upstream URL and licence metadata.
2. Inspect adapter request schema and runner. Confirm workspace-relative weather input validation, path traversal rejection, per-run output isolation, timeout handling, deterministic output discovery and native-output hashing.
3. Reproduce the documented constant-weather smoke in a clean Python 3.12 environment with the exact dependency versions recorded.
4. Run all GreenLight-specific tests and shared adapter contract tests.
5. Run the repository core suite separately; do not conflate its result with GreenLight-specific tests.
6. Run the relevant GitHub Actions workflows on the candidate commit. Record workflow run IDs and job conclusions. If a workflow is cancelled, rerun only after confirming the cancellation reason and obtaining supervisor approval.
7. Inspect raw native outputs and metadata. Verify declared native units/schema against upstream documentation and retain output hashes.
8. Confirm no code path writes GreenLight results into canonical pools or organism/process flux ledgers.
9. Update the README only if the exact evidence justifies a status change.

## Acceptance criteria

- Clean Python 3.12 runtime setup is documented and reproducible.
- Valid request smoke succeeds and emits a versioned result.
- Negative tests cover missing weather file, path traversal, malformed weather data, invalid units/schema, timeout, non-zero upstream exit, missing output, and workspace isolation.
- Every output is retained as native output with provenance and hashes.
- No canonical flux mapping is enabled.
- GreenLight CI is green on the same full commit SHA as the verification receipt.
- Documentation clearly separates adapter execution from crop calibration and validation.

## Required report

Include base and result SHAs; exact commands; OS/Python/dependency versions; test counts; workflow run IDs; native output hashes; licence/source provenance; failures; and claims not established.

**Supervisor disposition:** pending. No merge or maturity promotion is authorised by this ticket.
