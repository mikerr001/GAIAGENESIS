# ADR-0009: Adopt Replicad as the parametric solid-geometry kernel

- **Status:** Accepted for the first CAD-kernel integration; detailed UI and geometry contracts remain subject to verification.
- **Date:** 2026-12-29
- **Decision owners:** GAIAGENESIS project
- **Scope:** Engineering Design Environment geometry only. This decision does not select a biological, thermal, structural, fluid, or life-support solver.

## Context

The current engineering preview stores component dimensions and computes first-order envelope volume and surface area. That is useful for early bookkeeping, but it is not a CAD kernel: it cannot represent exact boundary-representation (B-rep) solids, boolean operations, fillets, constrained sketches, STEP exchange, or assemblies. GAIAGENESIS needs a reusable geometry foundation without attempting to write a CAD kernel from scratch.

The project also has constrained client hardware and needs a local-first browser workflow. The geometry engine should therefore be browser-capable, callable from a deterministic parameter specification, and isolated from the Python domain model.

## Decision

Use **[Replicad](https://github.com/sgenoud/replicad)** as the first parametric solid-geometry kernel, pinned as a Git submodule at:

- Upstream: https://github.com/sgenoud/replicad
- Pin: `7904f46d3f08f16198c8a218ae5df37cbb23d20d` (upstream v1.2.2)
- Local path: `tools/replicad`
- Upstream project licence: MIT
- Core OpenCascade WebAssembly package licence: LGPL-2.1-only (review and preserve its notices and distribution obligations independently of Replicad's MIT licence).

Replicad is a library, not a complete CAD application. GAIAGENESIS will own the domain-specific project model, component catalogue, design graph, requirements, revision history, provenance, and simulation mappings. Replicad will own geometric construction and exact solid operations. The browser scene is a view of the geometry result, never the authoritative project record.

## Why this choice

1. It is designed for browser-based code-CAD and integrates OpenCascade-backed B-rep operations.
2. It exposes a JavaScript/TypeScript API suitable for an embedded geometry worker rather than requiring a heavyweight desktop CAD installation.
3. Its upstream project documents STEP/STL export and mesh extraction for rendering.
4. Its MIT licence is compatible with an adapter-oriented integration, subject to the separate LGPL obligations of the OpenCascade WebAssembly package.
5. A pinned upstream submodule gives reproducible source provenance and allows us to preserve upstream code unchanged.

## Alternatives considered

| Option | Decision |
|---|---|
| Write a custom CAD kernel | Rejected. High engineering cost and unnecessary reinvention. |
| Three.js alone | Rejected as the geometry authority. It is a rendering engine, not an exact parametric B-rep CAD kernel. It may still be used for scene presentation. |
| Full FreeCAD desktop workflow | Retain as a possible expert interchange path, not the primary embedded browser editor. It imposes a larger desktop installation and a separate application workflow. |
| OpenStudio / EnergyPlus | Not a CAD-kernel substitute. Potentially useful later for building-like thermal/energy scenarios, but not a validated greenhouse, underwater habitat, or photobioreactor model without a defensible mapping. |
| BioSTEAM | Not a crop/algae growth model or general habitat simulator. Consider only for a future, bounded process/TEA subsystem if its assumptions match a defined process. |
| OpenModelica | Candidate for later coupled physical-system modelling, but too broad and heavy to adopt as the geometry kernel. |

## Integration boundary

The canonical design remains in GAIAGENESIS. The geometry adapter accepts a versioned, declarative request and returns a versioned result.

**Input contract (conceptual):**
- project, design revision, component and geometry parameter identifiers;
- explicit SI units at the GAIAGENESIS boundary (metres, square metres, cubic metres);
- a deterministic component primitive/feature recipe;
- parameter values and declared constraints;
- kernel identifier and pinned version.

**Output contract (conceptual):**
- success or structured failure with no partial geometry committed;
- kernel and adapter version;
- generated solid/assembly identifiers;
- volume, surface area, bounding box and centre of mass when the kernel can compute them;
- mesh payload or a reference to a generated mesh for the viewer;
- STEP/STL export artefacts when requested;
- warnings, tolerances, units and provenance.

The adapter must convert units explicitly. Replicad examples use millimetre-scale modelling values; GAIAGENESIS must not silently treat metres as millimetres. Store canonical parameters and feature recipes in project JSON; treat B-rep and mesh outputs as reproducible derived artefacts.

## Required engineering safeguards

- Never execute arbitrary user-supplied JavaScript in the main application origin. User extensions require a separate permissioned and sandboxed execution design.
- Run expensive geometry work in a Web Worker where practical; keep the UI responsive and provide cancellation/timeout behaviour.
- Dispose OpenCascade-backed objects deterministically where supported; test memory behaviour for repeated design revisions.
- Fail closed on invalid dimensions, non-finite values, unsupported feature recipes, kernel failures and unit mismatches.
- Keep geometry maturity separate from physics maturity. A valid solid is not evidence of structural, thermal, pressure, buoyancy, or underwater suitability.
- Keep the existing first-order geometry report available as a lightweight fallback and cross-check against exact-kernel results for simple primitives.
- Preserve upstream notices and review the LGPL-2.1-only obligations for the WASM dependency before distributing a bundled build.

## Consequences

- The repository gains a pinned upstream source dependency under `tools/replicad`.
- A Node.js build toolchain is required for the optional browser CAD bundle. The pinned upstream revision specifies Node `24.19.0`; its package manager metadata specifies npm `11.17.0`.
- The Python core remains installable and testable without Node or Replicad. Geometry-kernel integration is an optional capability, not a mandatory dependency of the accounting engine.
- The existing geometry preview must not be described as exact CAD until the adapter, worker, export and regression gates below pass.

## Acceptance gates before claiming CAD integration complete

1. A clean checkout initialises the pinned submodule at the exact commit above.
2. A reproducible, documented frontend build succeeds on supported Windows and Linux environments.
3. A worker-backed adapter creates a box, cylinder, hollow vessel, panel and port cut-out from SI-valued project parameters.
4. Kernel results agree with analytic primitive volume/surface-area results within declared tolerances.
5. STEP and STL exports reopen in an independent viewer/CAD application and preserve units and dimensions.
6. Invalid geometry and kernel exceptions produce structured errors and never overwrite the last valid revision.
7. Repeated create/edit/delete cycles show no unbounded WASM memory growth in the supported test envelope.
8. UI geometry and export receipts include kernel version, adapter version, input hash, unit system and maturity status.
9. Windows/Linux CI verifies the Python core remains independent of the optional Node build.

Until these gates pass, report this decision as **ADOPTED / INTEGRATION IN PROGRESS**, not IMPLEMENTED, TESTED, CALIBRATED or VALIDATED CAD capability.
