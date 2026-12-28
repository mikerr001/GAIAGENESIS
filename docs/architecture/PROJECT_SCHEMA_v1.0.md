# GAIAGENESIS Project Schema v1.0.0

**Document ID:** GAIAGENESIS-PROJECT-SCHEMA-001  
**Status:** Proposed canonical persistence contract; schema file is machine-readable and ready for validator integration.  
**Machine-readable source:** `src/gaiagenesis/schemas/project.schema.json`

## 1. Purpose and boundary

The project package is the durable, portable unit of work. It represents a design programme, not a single simulation run. It must preserve the user's objectives, requirements, engineering revisions, scenarios, studies, datasets and evidence references.

The JSON Schema validates document shape and basic field constraints. It does **not** prove:
- component/port references resolve;
- connections are physically compatible;
- geometry is manufacturable or structurally adequate;
- scenario values are realistic;
- a model is applicable;
- a simulation is scientifically valid.

Those are domain-validation responsibilities and must produce separate diagnostics.

## 2. Package invariants

1. Every project has one stable `project_id` and a declared `schema_version`.
2. IDs are stable within a project and are never silently reused for a different object.
3. `current_design_revision` must resolve to exactly one item in `design_revisions`.
4. A design revision is immutable after publication. Edits create a child revision with a parent reference.
5. A study pins one design revision and one scenario. Later edits do not mutate a historical study.
6. Dataset records include source, licence and SHA-256 content hash.
7. Units are explicit on all physical quantities; no implicit unit guessing.
8. Missing values remain missing. A missing value is not zero and must not be replaced with an undocumented default.
9. Unknown extension namespaces must be preserved during read/write cycles.
10. Project structural validation and engineering feasibility assessment are distinct.

## 3. Top-level object catalogue

| Object | Identity | Responsibility |
|---|---|---|
| Project | `project_id` | Lifecycle, objective and object registry |
| Requirement | `requirement_id` | Traceable need and acceptance method |
| Design revision | `revision_id` | Immutable engineering configuration |
| Component instance | `component_id` | A project-specific physical or logical element |
| Port | `port_id` | Typed interface on a component |
| Connection | `connection_id` | Directed relation between component ports |
| Scenario | `scenario_id` | Environment and external boundary conditions |
| Study | `study_id` | Reproducible question/configuration |
| Dataset | `dataset_id` | Source-controlled input data |
| Evidence claim | `evidence_id` | Claim, support status and applicability |

## 4. ID and revision policy

IDs use lowercase stable slugs in v1.0.0. The application should generate IDs; users may supply readable suffixes, but duplicate detection is mandatory. Do not derive identity from mutable display names.

Revision IDs are unique and immutable. A revision's component and connection arrays are a complete snapshot, not a patch. A variant is a new revision whose `parent_revision_id` points to the source revision.

The schema cannot enforce cross-object uniqueness or referential integrity. The ProjectValidator must report duplicate IDs, dangling references, invalid current revision pointers, parent cycles and missing scenario/study references.

## 5. Units, quantities and parameter provenance

Physical quantities use an object with numeric `value` and explicit `unit`; optional `basis` records wet/dry, per-area, per-volume, per-time or other denominators. `source_ref` links to a source/evidence record where available.

Component `parameters` remain definition-specific. A component definition must provide a versioned parameter schema and declare:
- canonical parameter key;
- value type;
- unit and quantity kind;
- bounds and enumerations;
- default, if any, plus its provenance;
- whether the parameter is required for a given analysis;
- mapping to model-specific inputs.

Do not allow arbitrary untyped numeric fields to enter scientific calculations merely because JSON accepts them.

## 6. Connection semantics

Connections are directional from source port to target port. The declared domain and medium must agree with port declarations. The validator checks port direction, domain, medium, quantity kind, unit dimensionality, cardinality and any declared capacity.

The project schema deliberately does not prescribe every engineering discipline's topology. Structural, hydraulic, gas, nutrient, thermal, electrical and information connections may require different validation plugins.

## 7. Status vocabularies

Project lifecycle status, design maturity, execution status, software capability status and scientific evidence status are separate axes. Do not collapse them into one green/red status.

Scientific module maturity retains the mandatory labels IMPLEMENTED / TESTED / CALIBRATED / VALIDATED. These labels must be attached to a named module/output and accompanied by evidence. Passing software tests alone cannot set CALIBRATED or VALIDATED.

## 8. Example minimal project

```json
{
  "schema_version": "1.0.0",
  "project_id": "kelp-lab-alpha",
  "name": "Enclosed Agriculture Concept",
  "description": "Initial project definition; no feasibility claim.",
  "created_at": "2026-12-29T08:00:00Z",
  "updated_at": "2026-12-29T08:00:00Z",
  "status": "draft",
  "current_design_revision": "design-r0001",
  "requirements": [],
  "design_revisions": [
    {
      "revision_id": "design-r0001",
      "created_at": "2026-12-29T08:00:00Z",
      "label": "Initial concept",
      "components": [],
      "connections": [],
      "maturity": "concept"
    }
  ],
  "scenarios": [],
  "studies": [],
  "datasets": [],
  "evidence": []
}
```

## 9. Validation layers

| Layer | Checks | Failure result |
|---|---|---|
| JSON Schema | Types, required fields, enums, basic formats | Schema diagnostic |
| Project integrity | Unique IDs, references, revision graph | Integrity diagnostic |
| Engineering graph | Port compatibility, topology, geometry constraints | Design diagnostic |
| Scenario readiness | Boundary completeness, units, ranges, time basis | Scenario diagnostic |
| Study readiness | Model capability, mappings, input completeness | Preflight block |
| Scientific assessment | Applicability, calibration, validation evidence | Evidence status; never silent pass |

## 10. Migration policy

- Every released schema has an immutable version.
- Migrations are explicit, deterministic and tested on representative fixtures.
- A migration writes a new project revision or package copy; it never destroys the source package.
- Unknown fields are rejected at the core object level unless placed in `extensions`; extensions are preserved.
- A failed migration leaves the original package intact.
- A schema migration does not imply that model parameters or scientific assumptions remain equivalent.

## 11. Acceptance criteria

- Schema parses under JSON Schema Draft 2020-12.
- Minimal example validates.
- Missing required fields, unknown top-level keys, malformed timestamps and invalid enums fail.
- ProjectValidator separately checks uniqueness and cross-object references.
- Round-trip read/write preserves extensions and stable IDs.
- Migration tests prove source preservation and deterministic output.
