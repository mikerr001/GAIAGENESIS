# GAIAGENESIS CAD Workbench

This optional browser workbench is the first executable Replicad integration surface.

## Requirements

- Node.js 24.19.0 and npm 11.17.0 (the pinned Replicad source toolchain).
- The GAIAGENESIS checkout with `tools/replicad` initialised at the repository-pinned commit.
- A modern browser with WebAssembly and WebGL support.

## Build from the repository root

The upstream Replicad package is built from the pinned source submodule; GAIAGENESIS does not copy or fork its implementation.

```sh
npm install --prefix tools/replicad/packages/replicad
npm run build --prefix tools/replicad/packages/replicad
npm install --prefix frontend/cad
npm test --prefix frontend/cad
npm run build --prefix frontend/cad
```

The static application is emitted to `frontend/cad/dist`. Start the Python preview with `gaiagenesis serve`, then open `http://127.0.0.1:8765/cad/`.

## Implemented in this slice

- Replicad/OpenCascade WebAssembly is initialised inside a dedicated Web Worker.
- Allow-listed box and cylinder recipes accept SI metre values and convert to millimetres at the kernel boundary.
- Exact B-rep geometry is tessellated for a lightweight Three.js viewport.
- STEP and binary STL export are available.
- Recipe validation rejects non-finite, non-positive, excessive and unsupported inputs.
- The CAD workbench loads project and component lists from the local GAIAGENESIS API and can save a validated box/cylinder parameter recipe into the selected component.
- Saving geometry uses the existing project geometry endpoint, which forks a new immutable design revision; the exact solid/mesh remains a derived browser artifact, not the project source of truth.
- CAD-to-project exchange is tested for SI dimensions, including cylinder radius-to-diameter conversion.

## Boundaries

This is an initial geometry vertical slice, not a general-purpose CAD application. It does not yet provide constrained sketches, feature history, assemblies, Boolean feature editing, parametric editing of existing solids, persistent B-rep storage, or solver mesh generation. It makes no structural, thermal, pressure, buoyancy, fluid, biological or life-support claims.

The Replicad package is MIT-licensed. Its OpenCascade WebAssembly dependency is LGPL-2.1-only; preserve its notices and complete a distribution review before publishing bundled binaries.
