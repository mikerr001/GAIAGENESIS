#!/usr/bin/env sh
set -eu
command -v node >/dev/null 2>&1 || { echo "Node.js 24.19.0 or newer is required." >&2; exit 1; }
node -e 'const [major,minor,patch]=process.versions.node.split(".").map(Number); if (major < 24 || (major === 24 && (minor < 19))) process.exit(1)' || {
  echo "Node.js 24.19.0 or newer is required." >&2
  exit 1
}
npm install --prefix tools/replicad/packages/replicad --workspaces=false
npm run build --prefix tools/replicad/packages/replicad --workspaces=false
npm install --prefix frontend/cad
npm test --prefix frontend/cad
npm run build --prefix frontend/cad
printf '%s\n' "CAD workbench built. Start GAIAGENESIS and open http://127.0.0.1:8765/cad/"
