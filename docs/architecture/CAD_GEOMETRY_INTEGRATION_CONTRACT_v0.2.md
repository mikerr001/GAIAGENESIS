# CAD geometry and solver exchange contract v0.2

**Status:** IMPLEMENTED for persistent STEP/STL storage, 2-D constrained point/line sketches, and versioned assembly definitions. The 3-D assembly mate solver and mesh-quality/solver validation remain NOT IMPLEMENTED.

## 1. Coordinate and unit boundary

- Project geometry and sketch coordinates are expressed in metres.
- The Replicad/OpenCascade workbench explicitly converts metres to millimetres at the kernel boundary.
- STEP exchange units are declared as millimetres for the current Replicad export profile.
- STL is a derived tessellation, not authoritative geometry.
- Assembly placements are right-handed homogeneous 4x4 transforms. Rotation blocks must be orthonormal with determinant +1; translation is in metres.

## 2. Persistent CAD artifacts

POST /api/projects/{project_id}/cad-artifacts accepts:
- component_id and primitive geometry in metres;
- kernel, kernel_version, input_sha256;
- step_base64 and stl_base64;
- optional solver_mesh containing format, units, coordinate_system, content_base64, and optional producer/element metadata.

The service validates the STEP exchange signature, binary STL minimum header length, base64 encoding, identifier boundaries, size limits, mesh format allow-list, and explicit mesh units/coordinate system. Each artifact is stored under a content-derived SHA-256 directory. A manifest records each file hash, byte count, producer, units and maturity. The selected component's geometry metadata references the artifact from a newly forked immutable design revision.

Artifact files are served through /api/projects/{project_id}/cad-artifacts/{artifact_id}/{filename}. The server permits only manifest, STEP, STL and the allow-listed solver-mesh filenames.

The server stores STEP/STL files as supplied. It does not silently rewrite, heal, simplify or repair B-rep topology. Repeated content produces the same artifact identity for the same project/component.

## 3. Constrained sketch contract

POST /api/sketch/solve accepts a contract_version 1.0 sketch with units m, unique point IDs, optional line segments and constraints. Supported constraints:

- fixed: one point and target x/y;
- coincident: two points;
- horizontal, vertical: two points;
- distance, horizontal_distance, vertical_distance: two points and target value;
- equal_length: four points defining two segments;
- angle: three points and target radians.

The deterministic GAIAGENESIS 2-D solver uses finite-difference Jacobians and damped Gauss-Newton iteration. Its receipt reports residuals, iteration count, estimated degrees of freedom, Jacobian rank and one of SOLVED, UNDER_CONSTRAINED, or OVER_CONSTRAINED_OR_UNSOLVED. Sketches can be stored on a component through /api/projects/{project_id}/components/{component_id}/sketches; this creates an immutable design revision and retains both definition and solve receipt.

This is a limited 2-D geometric constraint solver. It is not a symbolic solver, does not yet create OpenCascade faces/wires/extrusions from the sketch, and is not a 3-D assembly solver.

## 4. Assembly contract

POST /api/projects/{project_id}/assemblies accepts:
- contract_version 1.0 and units m;
- component placements with validated homogeneous transforms;
- mate definitions of type fixed, coincident, concentric, parallel, distance or angle, with two distinct placed component references and optional local frames.

The assembly definition is retained in the project extension namespace gaiagenesis.cad.assemblies, keyed by the immutable design revision. Placement transforms are validated. Mate definitions are retained with solver status NOT_IMPLEMENTED_3D_ASSEMBLY_CONSTRAINT_SOLVER; no motion, interference, contact or constraint solving is claimed.

## 5. Solver mesh exchange

Optional solver mesh formats accepted for byte-preserving storage are Gmsh .msh, VTK XML UnstructuredGrid .vtu, and Abaqus input .inp. Each import must declare units and coordinate system. Producer, producer version, node/element counts and element order may be recorded.

The current exchange service parses supported ASCII Gmsh 2.x, VTK XML UnstructuredGrid and Abaqus input files. It checks unique node/element IDs where applicable, finite coordinates, supported element types, declared counts and connectivity references; VTK cell arity is also checked. Valid files are labelled FORMAT_AND_CONNECTIVITY_CHECKED and the parsed counts/types/bounds are included in the artifact manifest. Unsupported binary/appended encodings are rejected rather than silently accepted. These checks do not validate element Jacobians/quality, boundary groups, physical groups, STEP-to-mesh geometric consistency, solver-specific suitability, mesh convergence or physical correctness. No mesh generation or FEA/CFD execution is performed.

## 6. Verification and non-claims

Regression tests cover artifact persistence and retrieval, content identity, input validation, sketch constraint solving and degrees-of-freedom reporting, assembly transform validation, and HTTP API persistence.

No structural, thermal, hydrostatic, buoyancy, pressure-vessel, fatigue, CFD, FEA or biological performance validation is implied by CAD file generation or storage.
