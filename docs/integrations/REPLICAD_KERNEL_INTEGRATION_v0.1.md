# Replicad Geometry Kernel Integration Contract v0.1

**Status:** First browser-worker vertical slice implemented for box and cylinder primitives; project-revision persistence, broader feature recipes, and solver geometry exchange remain pending.
**Related decision:** [ADR-0009](../architecture/ADR-0009-REPLICAD-CAD-KERNEL.md).
**Pinned upstream:** `tools/replicad` at `7904f46d3f08f16198c8a218ae5df37cbb23d20d` (v1.2.2).

## Purpose

Define the boundary between the GAIAGENESIS project/design domain and the Replicad/OpenCascade geometry runtime. The contract prevents geometry-library objects from becoming the source of truth for project state and prevents unit ambiguity.

## Responsibility split

| Concern | Owner |
|---|---|
| Project identity, design revisions, requirements, scenarios and evidence | GAIAGENESIS Python core |
| Component catalogue, connection graph and port semantics | GAIAGENESIS |
| SI-valued dimensions and parametric feature recipes | GAIAGENESIS project document |
| Exact solid construction, boolean operations and B-rep topology | Replicad/OpenCascade adapter |
| Interactive rendering and camera controls | Browser viewer |
| Simulation geometry mapping and solver-specific meshes | Dedicated model adapters |
| Structural/thermal/fluid/biological calculations | Separate domain solvers; never inferred from CAD |

## Geometry request

A request is immutable and contains:
- `contract_version`: `1.0`;
- `request_id`, `project_id`, `design_revision_id`, `component_id`;
- `units`: canonical input length `m`, area `m2`, volume `m3`;
- `kernel`: `replicad`;
- `kernel_version`: `1.2.2`;
- `recipe`: a declarative allow-listed feature tree (never executable source);
- `parameters`: finite numeric values with explicit units;
- `input_sha256`: hash of canonical request content excluding the hash field.

The adapter converts SI input to the kernel's modelling unit at one explicit boundary. The initial internal kernel unit is millimetres. All returned dimensional values are converted back to SI before crossing into GAIAGENESIS.

## Initial allow-listed recipe vocabulary

- `box`: length, width, height;
- `cylinder`: radius, height, axis;
- `hollow_box`: outer dimensions and wall thickness;
- `hollow_cylinder`: outer radius, inner radius, height;
- `union`, `subtract`, `intersect`: references to prior recipe nodes;
- `translate`, `rotate`: rigid transforms;
- `linear_pattern`: bounded repeated feature;
- `port_cutout`: typed circular or rectangular penetration through a named wall/face.

No arbitrary JavaScript, Python, native code, user plugin, or remote code reference is allowed in the recipe.

## Result contract

A successful result contains:
- request and input hashes;
- kernel, kernel version and adapter version;
- `status=success`;
- volume (m3), surface area (m2), axis-aligned bounds (m), and centre of mass (m), where available;
- mesh metadata and a derived mesh reference;
- optional STEP/STL artefact references;
- explicit tolerance, warnings and evidence/maturity labels.

A failed result contains `status=error`, a stable error code, a human-readable message, and diagnostics safe to show in the UI. No partial shape is published.

## Determinism and revision semantics

The same canonical request, pinned kernel, and supported runtime must produce geometrically equivalent output within declared numeric tolerances. The output hash is an artefact/provenance identifier, not a claim of bit-for-bit identical floating-point mesh ordering across platforms.

Geometry edits fork immutable design revisions. Derived geometry artefacts are cached by input hash and kernel/adapter version. A cache hit must still verify that the artefact metadata matches the requested component and revision.

## Required tests

- SI-to-mm and mm-to-SI conversion tests, including boundary values.
- Analytic box and cylinder volume/surface-area agreement.
- Hollow geometry and port cut-out topology tests.
- Invalid, zero, negative, NaN and infinite dimension rejection.
- Boolean failure handling and rollback to last valid revision.
- STEP/STL export and independent re-import checks.
- Worker cancellation, timeout and repeated-disposal tests.
- Cross-platform adapter contract tests.

## Non-claims

A watertight solid does not prove pressure integrity, structural safety, buoyancy, thermal control, gas transfer, biological productivity, ecological stability or life-support capability. Those require separate models, evidence and validation.
