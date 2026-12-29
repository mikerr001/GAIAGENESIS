# Running GAIAGENESIS in cloud workspaces

## GitHub Codespaces

The repository includes a development-container definition at `.devcontainer/devcontainer.json`. It provisions Python 3.12, Node.js 24 (for CAD frontend tooling), installs the core package and development dependencies, and forwards port 8765 as a **private** port.

1. Open the GAIAGENESIS repository on GitHub.
2. Select **Code → Codespaces → Create codespace on** `feature/chapter-15-monorepo-foundation` (or the branch you intend to work on).
3. Wait for the development container to finish creating.
4. In the Codespaces terminal, run:

   ```bash
   sh scripts/run-preview-codespaces.sh
   ```

5. Open the forwarded **GAIAGENESIS engineering workspace** port when Codespaces offers it. The application should appear in a browser tab.

The Codespaces preview binds to `0.0.0.0` inside the container so the Codespaces port proxy can reach it. Port 8765 is configured as private. **Do not change it to public:** the preview server does not implement user authentication and is intended for a private development workspace.

## Other cloud development environments

Any Linux container or VM with Python 3.12 or 3.13, Git, and network access for dependency installation can run the core application:

```bash
python -m pip install -e ".[dev]"
gaiagenesis serve --host 0.0.0.0 --port 8765
```

Expose port 8765 only through the provider's authenticated/private workspace proxy. Do not publish the unauthenticated preview server directly to the public internet.

## What runs in the base workspace

The base environment supports the GAIAGENESIS Python package, project workspace, browser preview, accounting and conservation engine, model registry, adapter orchestration, study receipts, dataset verification/analysis tools, and core regression tests.

Node.js 24 is available for the CAD frontend's build tooling. The CAD frontend build remains a separate step and is not automatically run when the Codespace starts.

## Upstream simulation runtimes

The upstream engines are deliberately isolated and are not all installed by the base development container. Some require separate Python environments, Julia, R, conda, large scientific dependencies, native libraries, substantial memory, or their own licence review. Initialize and run only the required pinned submodules/adapters for a given study. A Codespace with more CPU/RAM may be needed for some workloads; a small Codespace should be used for core development, not assumed to run every upstream engine simultaneously.

Git submodules remain pinned by the repository. The devcontainer does not automatically clone every upstream source, avoiding a large and unnecessary initial download. When needed, initialize the selected pinned source explicitly, for example:

```bash
git submodule update --init --recursive path/to/selected/submodule
```

## Reproducibility

Use the repository's pinned branch/commit and Python package metadata. Keep generated run outputs in the project workspace or a designated artifact store, and commit source code, configuration, manifests and small provenance records—not large transient simulation outputs. A Codespace is a working environment, not the authoritative backup: Git remains authoritative, and the portable flash drive remains a transfer/backup medium.
