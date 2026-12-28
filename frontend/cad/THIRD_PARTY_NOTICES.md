# Third-party notices

The CAD workbench uses these third-party projects:

- **Replicad 1.2.2** — MIT licence. The upstream source and its copyright notice are preserved in the `tools/replicad` submodule.
- **replicad-opencascadejs 1.2.1** — LGPL-2.1-only. This package supplies the OpenCascade WebAssembly runtime. Its licence file must accompany distributed builds.
- **Three.js 0.180.0** — MIT licence. Its licence file must accompany distributed builds.

The CAD build copies the upstream Replicad, OpenCascade WebAssembly and Three.js licence files into `dist/third-party-licenses/`. Do not distribute a bundled CAD build if any required notice is missing. Review the LGPL-2.1-only obligations for the actual distribution model before publishing or redistributing the built application.
