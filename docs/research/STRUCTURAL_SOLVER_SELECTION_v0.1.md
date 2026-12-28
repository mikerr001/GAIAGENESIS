# Structural Solver Selection and Integration Boundary v0.1

Status: engineering decision for an optional solver integration. No structural solver is yet integrated or validated in GAIAGENESIS.

## Decision

Select CalculiX (ccx) as the first optional structural-solver candidate. Keep it as an independently installed executable behind a GAIAGENESIS adapter. Do not vendor its binaries or link its source into the core package. The initial integration target is a small linear-static benchmark using an Abaqus-format input deck and explicit SI-consistent units.

This is a candidate selection, not an assertion that the adapter or a safe structural design already exists.

## Candidate comparison

| Candidate | Strengths | Integration cost / limitations | Decision |
|---|---|---|---|
| CalculiX | 3-D FEM; linear/nonlinear; static, dynamic and thermal analyses; Abaqus input format; Unix/Linux and Windows execution. Existing GAIAGENESIS mesh exchange checks Abaqus mesh syntax. | External executable required; input-deck generation and result parsing still need implementation; GPL-2-or-later requires distribution review before bundling. | First structural candidate |
| Elmer FEM | Broad multiphysics capabilities including structural mechanics, fluid dynamics, heat transfer and electromagnetics; Windows/Linux build routes documented. | Broader solver suite and input workflow than needed for the first structural vertical slice; separate mesh/solver contract required. | Candidate for later multiphysics |
| Code_Aster | Mature structural and thermomechanical solver with Python-based command environment and extensive verification suite. | Runtime environment and command workflow are comparatively specialised; deployment and packaging need separate feasibility assessment. | Advanced alternative |

## Why CalculiX first

1. Existing GAIAGENESIS mesh exchange accepts Abaqus-format mesh files. CalculiX uses the Abaqus input format, reducing format translation at the adapter boundary.
2. It is a standalone executable, consistent with the monorepo rule: upstream tools remain independent behind a JSON runner contract.
3. It has Windows and Unix/Linux execution paths, aligning with the project's development environments.
4. It is tractable for a first linear-static benchmark before adopting a full multiphysics suite.

The official project currently identifies version 2.24 and documents linear/nonlinear, static, dynamic and thermal capabilities. Its licence is GPL version 2 or later:
- https://calculix.de/
- https://www.dhondt.de/

Elmer's official repository describes structural mechanics, fluid dynamics, heat transfer and electromagnetics, and links Windows/Linux installation routes:
- https://github.com/ElmerCSC/elmerfem

Code_Aster's official product page describes structural mechanics and thermomechanics, Python extensibility and GPL distribution:
- https://code-aster.org/en/product/main

## Adapter contract to implement

The future adapter must:
- accept only a workspace-relative .inp file already present in the run workspace;
- reject path traversal, symlinks escaping the workspace, unexpected extensions and oversized input decks;
- resolve the executable from an administrator-configured path or PATH, never from request-controlled command strings;
- invoke the solver without a shell, with a hard timeout and per-run working directory;
- record executable path/version, exact input hash, environment summary, stdout/stderr hashes, exit code and generated artefact hashes;
- preserve raw .dat, .frd, .sta and other solver outputs without claiming that their existence proves convergence;
- parse convergence and result fields only through a versioned parser with fixtures from known solver runs;
- emit NOT_ASSESSED until the benchmark and result parser are independently checked.

## First verification ladder

1. Deck admission: validate mesh connectivity, units, element types, material definitions, boundary conditions and load definitions.
2. Solver execution: run a pinned small benchmark with a clean workspace and bounded resources.
3. Analytical comparison: compare cantilever-beam deflection and stress against a closed-form reference in the linear-elastic regime, documenting assumptions and expected error.
4. Mesh convergence: repeat with at least three mesh densities and report convergence of the quantity of interest.
5. Independent review: have a competent structural analyst review element choice, supports, loads, material data and interpretation before use in design decisions.

A solver exit code of zero is not proof of convergence. A converged mesh is not proof that the physical model is appropriate.

## Explicit exclusions

The first integration does not certify:
- underwater pressure-vessel or enclosure collapse resistance;
- shell buckling, geometric imperfections or nonlinear post-buckling;
- fatigue, fracture, creep, corrosion or material ageing;
- tether, anchor, mooring, wave or current loading;
- fluid-structure interaction, impact or slamming;
- safety factors, code compliance or human-occupancy safety.

Thin-walled underwater structures require geometry-specific shell/solid modelling, measured material properties, external-pressure load cases, imperfection sensitivity and specialist review. Static buoyancy and hydrostatic pressure screening do not substitute for those analyses.

## Licensing and distribution

Keep CalculiX an optional external executable. Before distributing binaries or source, review GPL-2-or-later obligations and dependency licences for the exact release. Do not copy CalculiX source into the GAIAGENESIS Python package or imply that the GAIAGENESIS repository licence automatically covers it.

## Current maturity

- Solver selection assessment: IMPLEMENTED as a documented engineering decision.
- CalculiX adapter: NOT IMPLEMENTED.
- Structural benchmark: NOT RUN.
- Structural model: NOT CALIBRATED / NOT VALIDATED.
