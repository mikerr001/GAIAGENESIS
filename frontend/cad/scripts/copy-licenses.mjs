import { mkdir, copyFile, access } from "node:fs/promises";
import { resolve } from "node:path";

const root = resolve(import.meta.dirname, "../../..");
const dist = resolve(root, "frontend/cad/dist/third-party-licenses");
const sources = [
  [resolve(root, "tools/replicad/LICENSE"), "Replicad-MIT.txt"],
  [resolve(root, "frontend/cad/node_modules/replicad-opencascadejs/LICENSE"), "replicad-opencascadejs-LGPL-2.1-only.txt"],
  [resolve(root, "frontend/cad/node_modules/three/LICENSE"), "Three.js-MIT.txt"]
];

await mkdir(dist, { recursive: true });
for (const [source, name] of sources) {
  await access(source);
  await copyFile(source, resolve(dist, name));
}
console.log("Third-party CAD licence files copied.");
