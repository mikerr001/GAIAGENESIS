# GAIAGENESIS Agent Work Audit & Recovery Strategy
**Supervision record:** 2026-12-29  
**Target branch:** `feature/chapter-15-monorepo-foundation`  
**Status:** strategy and audit baseline; no merge authorised  
**Purpose:** convert agent activity, integration failures and scientific/engineering gaps into a controlled recovery programme.

> **Evidence boundary.** This review is based on the accessible project conversation history, the repository's branch README and `.gitmodules`, and the latest reported agent outcomes. The six ChatGPT share URLs supplied for this task could not be opened by the available retrieval path. Their contents have therefore not been represented as inspected evidence. Before treating this as a complete transcript-level audit, import their relevant messages/logs into the repository or paste/export them into the project. Claims below are labelled as repository-stated, conversation-reported, or recommendations; they are not silently upgraded into independently reproduced results.

---

## 1. Executive supervisory assessment

GAIAGENESIS has made substantial progress on **software architecture, provenance, adapter isolation, deterministic accounting and reusable engineering previews**. The strongest architectural decision remains the Chapter 15 principle: **the monorepo is a container for independently maintained upstream tools, not a mandate to fuse their source code**. The versioned JSON runner contract, allow-listed subprocess execution, immutable receipts, source pinning, native-output preservation and fail-closed behaviour are sound foundations.

The principal risk is now **breadth outrunning scientific closure**. The repository can invoke an increasing number of tools, but many outputs are still exploratory, native-only, uncalibrated or not eligible for the shared C/N/P/O/H2O ledger. A green software smoke is evidence that a process executed—not that the model is scientifically suitable, that its units are correctly interpreted, or that its outputs represent the target underwater/ASAL system.

The next phase should not be “integrate everything.” It should be **prove one end-to-end, auditable vertical slice**, then expand by evidence class:

1. Freeze the canonical state, units, signs, time semantics and evidence rules.
2. Select one bounded scenario and one model chain with a clear scientific role.
3. Make every adapter reproducible in a clean, pinned runtime.
4. Prove native-output parsing and unit conversion against known reference cases.
5. Only then admit derived fluxes into the canonical ledger.
6. Build calibration and independent validation datasets before making performance claims.
7. Keep unsupported capabilities visibly unavailable rather than simulating completeness.

**Supervisory decision:** continue on the existing feature branch; do not merge, delete upstream source, rewrite project requirements or relax maturity labels to make a dashboard look complete. Require a test/evidence receipt for every claimed capability.

## 2. What the repository actually says

The branch README describes the following implemented/tested foundations:

- Canonical C, N, P, O and H2O state pools; source-to-destination flux conventions; conservation audits; multi-inventory transfers and reaction-extent accounting.
- Deterministic fixed-step and multi-rate scheduling.
- PBR native-state snapshots, including biomass quotas, dissolved concentrations, liquid water and headspace oxygen; explicitly snapshots, not inferred process fluxes.
- Versioned adapter envelopes, fail-closed subprocess runner, model registry/preflight and immutable study receipts with request/result hashes and pinned source metadata.
- Explicitly declared organism/process fluxes and zero-order-hold integration with strict coverage/no extrapolation.
- Evidence-linked calibration/validation diagnostics that do not automatically promote model maturity.
- Thermal RC and hydrostatic/buoyancy/Darcy screening, explicitly limited in scope.
- Twelve pinned Git submodules in the current branch manifest.
- SIMOC, PBR adapters, CNW-Grass, Energy Cascade, AquaCrop and GreenLight integration at differing maturity levels.
- A Replicad CAD workbench with a limited 2-D constraint solver, STEP/STL persistence and mesh-file exchange; no full 3-D assembly solve, FEA or CFD.

The README also explicitly states important absences: no species-specific growth equations, no accepted biological calibration, no independent species-specific validation, no validated underwater/ASAL crop performance, no structural solver integration, and no human life-support claim. It identifies Tubular PBR, FarmingPy, OpenAlea model packages, Pomona and Agronaut as not yet fully adapted; MAGMA as licence-blocked; SERENITY as on hold; BioSim as reference-only.

### Reported agent outcomes (not all independently rerun in this review)

| Workstream | Reported outcome | Supervisory interpretation |
|---|---|---|
| Core package/CI | Earlier baseline: 196 tests passed on Ubuntu and Windows, Python 3.12; wheel/sdist and clean install passed. Later repository README reports 306 tests passed on both platforms at commit `b55908b`. | Treat each result as commit-specific. Do not combine counts or assume the latest branch head has the same result. Re-run at the exact candidate commit. |
| Upstream model integration | SIMOC and PBR adapters reportedly executed against pinned sources; CNW-Grass reference smoke passed in isolated conda runtime. | Runtime success only. Verify licences, model scope, parameter provenance and native-output semantics independently. |
| CAD | Replicad v1.2.2 pinned; build/runtime/export and licence checks reportedly passed. | Useful geometry workbench, not a structural solver. CAD tests marked pending in the README must be rerun on the current commit. |
| AquaCrop | v7.3 compiled and Ottawa reference outputs reportedly matched. | Good reproducibility smoke for an upstream field-crop model; not Kenya ASAL calibration and not hydroponics/underwater evidence. |
| Energy Cascade | Seven-day run reportedly passed. | Treat as exploratory controlled-environment lettuce candidate; no canonical flux admission until equations, units and outputs are audited. |
| GreenLight | Agent reported an executable adapter with strict request contract, workspace-contained weather input, per-run output isolation, native-unit/schema checks, no canonical-ledger mapping, 12 upstream tests and a one-day constant-weather smoke. | Sensible adapter boundary. Constant-weather smoke is a software fixture, not crop validation. The later CI result was reported as pending; do not label the full adapter CI green until the exact workflow is verified. |
| Environment portability | Termux/Ubuntu Python 3.14.x failed against project constraint `>=3.12,<3.14`; Python 3.12/3.13 is the declared support range. | Environment mismatch, not a reason to weaken the project constraint. Provide a deterministic supported runtime and a clear unsupported-runtime diagnostic. |
| CAD/physics maturity | Thermal RC and engineering screening are implemented as bounded approximations. | Keep them labelled `ARCH_EXPLORE`; add benchmark cases before stronger claims. |
| Coupling/biology | Canonical ledgers and explicit synthetic fluxes exist; species kinetics and validated crop/algae coupling do not. | This is the critical scientific gap. Do not infer growth, uptake, oxygen production or crop yield from inventory bookkeeping. |

### Evidence hygiene issue to resolve

The branch README contains multiple historical commit references and workflow claims: 306-test core CI at `b55908b`, upstream integration at a preceding `6f6afa7`, while the latest GreenLight agent report cited a different later commit (`a5a5208d99ff`) and a pending expanded CI. These may describe sequential commits, but they are not interchangeable. Establish a single **release evidence ledger** keyed by commit SHA, workflow run ID, platform, Python version, test count, smoke dataset and outcome. A statement such as “all tests pass” must always identify the commit and workflow.

## 3. Root-cause map: why progress is getting stuck

### A. Runtime fragmentation
Different upstream projects use different languages, package managers, compilers and versions (Python, Fortran, Julia, MATLAB/Octave-like workflows, Node/WebAssembly, conda and native binaries). Installing everything into one environment creates dependency collisions and makes local reproduction expensive—especially on constrained Android/Termux and older Windows hardware.

**Recovery:** keep the core environment minimal; give each heavy upstream runtime its own reproducible environment/container or executable profile. The adapter invokes it through the existing runner contract. Never make an optional scientific model a mandatory dependency of the core package.

### B. Source availability is not API availability
A submodule can clone successfully while offering no stable callable API, parameter schema, deterministic output location or machine-readable result. Tubular PBR is the documented example: source is present, but its current Julia script is not a parameterized service.

**Recovery:** classify each upstream as (1) callable API, (2) CLI/batch executable, (3) script requiring a thin wrapper, (4) research code requiring a maintained fork, or (5) reference-only. Do not spend adapter effort before proving a minimal reproducible invocation.

### C. Native outputs are not canonical fluxes
Models report different quantities, time bases, compartments, units and conventions. A crop model's yield or biomass output is not automatically an elemental carbon/nitrogen flux. A PBR concentration snapshot is not a production rate.

**Recovery:** require an explicit output dictionary and dimensional derivation for every mapping. Preserve raw output. Add a conversion layer with unit tests and balance tests. If a quantity cannot be derived defensibly, return it as native-only metadata and block ledger mapping.

### D. Scientific validation is behind software integration
The software architecture supports calibration and validation receipts, but accepted, taxon-matched, scenario-relevant datasets and justified parameter bounds remain scarce. A dataset from a different strain, crop cultivar, climate, growth regime or reactor geometry cannot be substituted without an explicit transferability argument.

**Recovery:** build a dataset admission pipeline before parameter fitting. Separate calibration and validation by dataset identity and provenance; document species/strain/cultivar, conditions, measurement method, units, uncertainty and licensing. Keep synthetic fixtures out of evidence datasets.

### E. CI status is not a unified release gate
Different workflows test different commits and scopes. Optional runtimes may be unavailable in a default CI worker. A green core workflow can coexist with a pending adapter, CAD or native-model workflow.

**Recovery:** define a CI matrix with explicit tiers and report each independently. No dashboard or README aggregate should imply every optional runtime was tested when only the core suite ran.

### F. Agent work can create parallel, overlapping claims
Several agents may add similar adapters, docs or schemas, or report completion before a dependent workflow has finished. This produces duplicate abstractions, stale docs, incompatible contracts and ambiguous “latest” status.

**Recovery:** one workstream owner per interface; a central integration queue; immutable task IDs; dependency graph; required artifact and evidence receipt; no merge until the supervisor's acceptance gate passes.

## 4. Innovative recovery strategies

The strategies below are designed to reduce work, not merely add more infrastructure.

### Strategy 1 — Upstream mirror + adapter-first cloning (preferred for fragile dependencies)

For a dependency that is difficult to install, unstable upstream, or likely to change, create a **separate fork/mirror** under the project owner's GitHub account or a dedicated organisation. Keep the original upstream remote recorded. The mirror is not an excuse to silently modify upstream code.

Use this sequence:

1. Keep the upstream Git submodule pinned to a known commit where possible.
2. Create a fork/mirror only when a concrete patch, reproducibility fix or long-term availability need exists.
3. Add an upstream remote and a documented sync procedure.
4. Put project-specific changes in a small patch series or clearly named branch.
5. Preserve the original licence and all notices; record the exact commit, patch hash and modifications.
6. Add an automated upstream-drift check and a smoke test against the mirror.
7. Never replace the upstream source with a fork without recording why and how to return to upstream.

**When to use:** source disappears, upstream is unmaintained, installation needs a small reproducibility patch, or the project needs a stable interface.  
**When not to use:** merely because the dependency is inconvenient, or because a clone appears easier than understanding its API.

### Strategy 2 — Compatibility shims instead of invasive rewrites

Where upstream code is close to usable, create a small wrapper that translates the GAIAGENESIS request into the upstream CLI/API and normalizes only the process boundary—not scientific meaning. Examples include a Julia command wrapper for Tubular PBR, a conda-run wrapper for OpenAlea, or a compiled-binary wrapper for AquaCrop.

A shim must:
- accept a versioned JSON request;
- validate all required parameters before launch;
- create a unique run workspace;
- copy only allow-listed inputs;
- set deterministic environment variables/seeds where supported;
- capture stdout, stderr, exit code and runtime version;
- reject path traversal and undeclared files;
- locate outputs using explicit expected paths, not “latest file” heuristics;
- hash raw inputs and outputs;
- return a versioned result with native units and schema;
- fail closed on timeout, missing output or unit mismatch.

This avoids forking an entire scientific codebase just to make it callable.

### Strategy 3 — Runtime capsules and “one model, one environment”

Create a runtime profile for each external model: lockfile/environment spec, OS support, language/compiler versions, install command, smoke command, expected runtime and known failure modes. Heavy environments should be installed only when selected.

Use:
- Python venv/uv for Python-only adapters;
- conda/mamba for OpenAlea and complex scientific stacks;
- dedicated compiled binaries for Fortran tools;
- pinned Node for Replicad build;
- Julia project manifests for Julia tools;
- OCI containers where a supported Linux container runtime exists;
- a no-container subprocess profile for Termux/Windows where containers are unavailable.

**Important:** do not force Docker onto the phone. The adapter contract should be independent of whether the runtime is a local venv, conda env, binary, container or remote worker.

### Strategy 4 — Capability routing rather than “one model does everything”

Create a scenario-to-model capability registry. Each model advertises supported domain, crop/species, geometry, environment, time resolution, input requirements, output variables, licence, runtime and evidence maturity. The orchestrator selects only models compatible with the scenario.

Examples consistent with current evidence:
- AquaCrop: soil-based field/ASAL crop scenario candidate.
- GreenLight: greenhouse tomato/climate/energy candidate.
- Energy Cascade: exploratory controlled-environment lettuce candidate.
- CNW-Grass: ADEL-Wheat/Soissons field/soil reference profile.
- SIMOC: system-level agent-based life-support reference model, subject to licence and scope checks.
- PBR tools: reactor/process candidates, with species and process scope explicit.

Do not use a model outside its documented domain just because an adapter exists.

### Strategy 5 — Native-output quarantine and two-phase admission

Every adapter result enters a **native-output quarantine** first. It is stored, hashed and inspectable, but cannot alter canonical shared state. A separate reviewed mapping package then promotes selected outputs into ledger-eligible fluxes.

Admission checklist:
1. output field and unit are documented by upstream source;
2. dimensional analysis is correct;
3. time interval and compartment are explicit;
4. conversion to canonical element/pool is justified;
5. direction/sign convention is explicit;
6. mass balance closes within a declared tolerance;
7. reference case and regression test exist;
8. reviewer approval and evidence status are recorded.

This formalizes the README's current “mapping disabled pending audit” principle and prevents accidental scientific overreach.

### Strategy 6 — Cross-model “shadow runs” for discrepancy detection

For overlapping domains, run two models on the same bounded input and compare only genuinely comparable outputs. For example, use two crop candidates on a controlled-environment scenario only after aligning crop, cultivar, climate, substrate, time basis and boundary conditions. Differences become a discrepancy report, not an averaged answer.

A shadow-run report should show:
- input equivalence and mismatches;
- output definitions/units;
- time alignment;
- normalized residuals and uncertainty where available;
- likely structural reasons for divergence;
- which output is admissible for which purpose.

Never average models simply to hide disagreement. Disagreement is diagnostic evidence.

### Strategy 7 — Analytical “truth anchors” before expensive simulation

Before trusting FEA, CFD or biological models, build cheap analytical benchmarks:
- hydrostatic pressure against ρgh;
- buoyancy against displaced-fluid weight;
- pipe pressure loss against Darcy–Weisbach reference cases;
- thermal RC against a closed-form first-order transient;
- elemental ledger against hand-calculated conservation examples;
- geometry against known primitive volume/area and STEP/STL round-trip checks.

A numerical model must reproduce its truth anchors within declared tolerances before it is used in a larger scenario. This is especially valuable where the laptop cannot run heavy simulations.

### Strategy 8 — Dataset-first model development and synthetic-data firewall

Create a data admission manifest with dataset DOI/URL, licence, taxon/cultivar, conditions, measured variables, units, sample count, uncertainty, preprocessing, split role and reviewer decision. Add a rule that synthetic fixtures are tagged `SYNTHETIC_TEST_ONLY` and are rejected by calibration/validation commands.

Where no suitable public dataset exists, the model remains `ARCH_EXPLORE` and the project writes an experimental measurement plan rather than inventing a calibration.

### Strategy 9 — Portable developer profiles for phone and low-memory machines

The authoritative project remains Git; the 16 GB flash drive is a backup/transfer medium, not the master. Keep a small **core profile** that runs on Python 3.12/3.13 without installing optional model dependencies. Heavy runtimes are on-demand.

For Termux:
- do not try to install the unsupported Python 3.14 runtime into the project venv;
- use a supported Python 3.12/3.13 environment if available, or use the phone as Git/editor/remote-control client;
- preserve the declared `>=3.12,<3.14` requirement;
- provide a clear preflight error that names detected Python version and supported versions;
- use GitHub Actions or a supported Windows/Linux machine for heavyweight model tests.

For Windows, keep the core path free of Node/Fortran/conda unless the user explicitly builds those components.

### Strategy 10 — Agent contracts, not open-ended parallel coding

Every agent receives a bounded task packet containing:
- task ID and one-sentence objective;
- exact branch and base SHA;
- allowed paths and forbidden paths;
- upstream dependency and pinned commit;
- interface contract/schema;
- test command and expected baseline;
- scientific/licensing constraints;
- deliverables;
- acceptance criteria;
- reporting format.

Agent completion must include commit SHA, changed files, tests actually run, logs/CI run IDs, known failures, claims not established and recommended next dependency. “Implemented” without a commit and reproducible test is not accepted.

### Strategy 11 — Contract tests generated from model manifests

For each adapter, derive tests from its manifest: valid request, missing field, invalid unit, invalid path, timeout, non-zero exit, malformed JSON, missing output, output hash stability, workspace isolation and unsupported capability. Reuse one contract-test harness across all adapters.

This catches interface drift early and reduces bespoke test maintenance.

### Strategy 12 — A “model readiness scorecard” that cannot be gamed

Score each model across separate dimensions rather than one inflated completion percentage:

- source/licence admission;
- reproducible runtime;
- request/response contract;
- native-output integrity;
- unit/dimensional audit;
- analytical benchmark;
- calibration evidence;
- independent validation;
- scenario applicability;
- operational robustness.

The scorecard must show missing evidence and must not average away a zero in a critical dimension. Software readiness and scientific readiness are separate axes.

## 5. Upstream strategy register

| Component | Current role / reported state | Recommended next action | Do not do |
|---|---|---|---|
| SIMOC-ABM | Runtime adapter reportedly executes; GPL-3.0 admission pending. | Complete licence compatibility review, record obligations, scope and deterministic smoke. | Redistribute or bundle without licence decision. |
| Tubular PBR | Julia source pinned; no callable parameterized API documented. | Prototype a Julia Project.toml wrapper; identify input/output files; build one deterministic fixture. Fork only if a minimal upstream patch is unavoidable. | Rewrite the model or claim integration because the submodule clones. |
| FarmingPy | Pinned, not yet adapted. | Inspect package API, supported crops and input/output types; decide whether it contributes a distinct capability. | Add a duplicate crop model without a use case. |
| OpenAlea.Core / CNW-Grass | CNW-Grass wheat reference profile reportedly runs in isolated conda. | Freeze environment lock; document profile scope; map outputs only after unit audit. | Treat wheat/soil results as Kenyan ASAL or hydroponic validation. |
| Pomona | Pinned source; integration pending. | Inspect its exact role/API and decide whether it is a model, utility or reference. | Build a generic adapter before role is known. |
| Agronaut | Pinned source/docs/tests/datasets; integration pending. | Audit sensor/data/calculator functions; select a narrow import/use case. | Treat sensor or dataset functionality as a validated crop model. |
| PBR Digital Biosphere | Existing project source; adapters exist for selected modules. | Maintain source provenance and taxon restrictions; keep snapshots distinct from fluxes. | Infer biology from snapshot conversion. |
| Replicad | CAD kernel; limited sketch/geometry workbench. | Finish current CI; add analytical geometry tests and export round-trip checks. | Call it FEA/CFD or a complete CAD solver. |
| AquaCrop | Fortran field-crop candidate; Ottawa reference smoke reported. | Keep ASAL field profile separate; document weather/soil/crop inputs; acquire Kenyan calibration evidence. | Re-label Ottawa smoke as Kenyan validation. |
| Energy Cascade | Controlled-environment lettuce candidate; seven-day smoke reported. | Audit model equations and native units; preserve native outputs; add a reference fixture. | Map outputs to canonical ledger before a defensible derivation. |
| GreenLight | Tomato greenhouse candidate; adapter and constant-weather smoke reported. | Verify latest CI; add weather provenance and output-schema regression; then build a real dataset workflow. | Treat constant-weather smoke as crop validation or ledger flux. |
| MAGMA | Licence terms block current admission. | Legal/licence review; seek alternative implementation or permissive upstream if required. | Copy code or remove licence notices. |
| SERENITY | On hold. | Keep out of critical path until scope, licence and reproducible runtime are demonstrated. | Let it block core product completion. |
| BioSim | Reference-only. | Use for architecture/research comparison only. | Represent it as integrated runtime. |

## 6. Prioritised execution plan

### P0 — Establish one trustworthy baseline (first)
1. Record current feature-branch HEAD SHA and working-tree status.
2. Run core tests on Python 3.12 and 3.13; record exact logs and versions.
3. Run wheel/sdist build, clean install and CLI smoke.
4. Run adapter contract tests independently of optional upstream runtimes.
5. Re-run each claimed optional smoke in its own runtime; mark unavailable checks as pending, not passed.
6. Create a machine-readable CI/evidence ledger keyed by commit SHA and workflow run.
7. Resolve README status drift: separate current verified results from historical results.

**Exit condition:** every public completion claim maps to an exact commit and test/evidence receipt.

### P1 — Prove the first scientific vertical slice
Choose a bounded scenario (recommend a controlled, well-instrumented PBR process + a simple crop/process exchange only where real measurements exist). Define:
- one species/strain and one crop/cultivar;
- physical compartments and boundary conditions;
- a shared clock and sampling cadence;
- explicit C/N/P/O/H2O state variables and units;
- flux sign and interval semantics;
- measured input/output dataset;
- analytical balance checks and uncertainty.

Keep underwater and Kenya ASAL as distinct scenario instances of the same generic architecture. Do not claim the first slice validates both environments.

**Exit condition:** a complete reproducible run with raw native outputs, reviewed conversions, conservation residuals, dataset provenance and independent validation plan.

### P2 — Finish high-value adapters
Prioritise by demonstrated value and achievable testability, not by number of submodules:
1. GreenLight adapter CI and native output regression.
2. AquaCrop project-package workflow and output audit.
3. Tubular PBR callable wrapper feasibility spike.
4. CNW-Grass locked runtime and documented wheat profile.
5. FarmingPy/OpenAlea/Pomona/Agronaut role-and-value review before coding.

**Exit condition:** each adapter has an owner, manifest, runtime capsule, contract tests, smoke fixture, licence record and limitations.

### P3 — Engineering credibility
1. Complete Replicad CI and geometry benchmark tests.
2. Implement the selected FEA candidate only after analytical benchmark and input/output format contract.
3. Keep CFD out of the critical path until geometry, mesh quality, boundary conditions and validation data are available.
4. Extend thermal/hydrostatic models only through benchmarked, declared assumptions.

**Exit condition:** benchmarked engineering modules with explicit scope and no unsupported multiphysics claims.

### P4 — Product integration and release
1. Freeze public API and adapter schema versions.
2. Build capability routing and model readiness scorecard.
3. Add reproducible one-command scenario profiles.
4. Generate a release evidence bundle automatically.
5. Merge only after explicit approval and a clean release gate.

## 7. Mandatory agent supervision protocol

Every work item must use this report structure:

```text
TASK ID:
AGENT / OWNER:
BASE BRANCH + BASE SHA:
OBJECTIVE:
FILES ALLOWED TO CHANGE:
UPSTREAM REPOSITORY + PINNED COMMIT:
CONTRACT / SCHEMA:
IMPLEMENTATION SUMMARY:
COMMANDS ACTUALLY RUN:
TEST RESULTS (include platform, runtime version, counts):
CI WORKFLOW RUN IDS:
LICENCE / DATA PROVENANCE:
KNOWN FAILURES:
CLAIMS NOT ESTABLISHED:
FILES + COMMIT SHA:
NEXT DEPENDENCY:
SUPERVISOR ACCEPTANCE: ACCEPT / REVISE / REJECT
```

### Acceptance rules
- No “done” based solely on code generation or local import success.
- No tests claimed unless the command ran and its exit status/log is available.
- No validation claim based on synthetic fixtures.
- No source fork/clone without licence and provenance review.
- No adapter may write directly into canonical state outside the reviewed coupling layer.
- No branch merge without supervisor approval.
- No destructive reset, force-push, submodule replacement or dependency upgrade without an explicit change plan.
- Every failure must produce a reproducible issue, not a hidden workaround.

## 8. Release gates

| Gate | Required evidence | Failure response |
|---|---|---|
| G0 Source integrity | Pinned commit, licence, upstream URL, patch/mirror provenance. | Block admission. |
| G1 Runtime reproducibility | Clean environment, deterministic smoke, recorded versions. | Keep adapter experimental. |
| G2 Interface integrity | Schema validation, timeout, isolation, failure-path tests. | Block orchestration. |
| G3 Native output integrity | Output files, hashes, schema, native units, provenance. | Quarantine result. |
| G4 Scientific mapping | Dimensional derivation, reference case, conservation checks. | Disable canonical mapping. |
| G5 Calibration | Relevant measured dataset, documented fitting method and bounds. | Keep `ARCH_EXPLORE`. |
| G6 Independent validation | Separate validation data, acceptance criteria and reviewer decision. | Do not claim validated. |
| G7 Scenario applicability | Taxon/cultivar, environment and geometry match or justified transferability. | Restrict scenario selection. |
| G8 Release | Core + selected adapter CI green at same commit, documentation aligned, approval recorded. | Do not merge/release. |

## 9. Immediate tickets to open

1. **SUP-001 — Commit-indexed evidence ledger:** reconcile 196/259/306 test reports and all adapter/CAD/crop workflows by SHA and CI run.
2. **SUP-002 — GreenLight release gate:** verify adapter tests and latest CI on the actual branch head; retain native-only output status.
3. **SUP-003 — Python support preflight:** provide a precise diagnostic for Python 3.14 and supported Python 3.12/3.13; preserve `requires-python`.
4. **SUP-004 — Adapter contract test harness:** shared negative-path tests for all subprocess adapters.
5. **SUP-005 — Tubular PBR feasibility spike:** determine whether a thin Julia wrapper can invoke the existing source without forking.
6. **SUP-006 — Upstream mirror policy:** define when to fork, how to sync upstream, patch tracking and licence review.
7. **SUP-007 — Native-output mapping dossiers:** separate dossiers for GreenLight, AquaCrop and Energy Cascade; no canonical mapping until signed off.
8. **SUP-008 — Dataset admission and synthetic firewall:** machine-readable dataset registry and validation split checks.
9. **SUP-009 — CAD analytical benchmark pack:** geometry, STEP/STL and sketch solver truth anchors; rerun on current CI.
10. **SUP-010 — First end-to-end validated slice:** define the smallest measurable algae/process/crop chain and its experimental data plan.

## 10. Decisions required from supervision

The following decisions should be recorded before agents expand scope:

- Which single scenario is the first end-to-end scientific demonstration: controlled-environment, underwater, or Kenya ASAL? The architecture can support all, but the first validation campaign should be narrow.
- Which species/strain and crop/cultivar have the strongest accessible, compatible measured datasets?
- Which upstream repositories may be forked, and under what licence/provenance policy?
- Which optional model runtimes can be supported in CI, and which are smoke-tested only on a designated workstation?
- What evidence thresholds define acceptance for each model output and for conservation residuals?

Until these decisions are made, agents should focus on reproducibility, contracts, test coverage, dataset admission and output audits—not adding more model names to the registry.

---

## 11. Final supervisory conclusion

The project is not starting from zero: its architecture and integration discipline are real assets. The risk is confusing **integration breadth** with **validated system capability**. The most innovative path is not to clone every repository or build a giant unified simulator. It is to create a disciplined ecosystem of pinned upstream tools, small compatibility shims, isolated runtimes, capability-aware routing, native-output quarantine, analytical truth anchors and evidence-gated coupling.

Cloning/forking is a strategic recovery tool—not the default. Prefer upstream pinning plus a thin adapter; mirror or fork only to solve a demonstrated reproducibility or maintenance problem. Keep the scientific master state under GAIAGENESIS control, preserve upstream models as independent engines, and make every claim traceable to code, data, a run and a reviewer.

**Recommended next action:** execute SUP-001 and SUP-002 first, then select the P1 vertical slice. This will turn the current collection of promising integrations into a defensible engineering and scientific platform.
