import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";
import initOpenCascade from "replicad-opencascadejs";
import { setOC, makeBaseBox, makeCylinder } from "replicad";

const wasmPath = fileURLToPath(import.meta.resolve("replicad-opencascadejs/wasm"));
const oc = await initOpenCascade({ locateFile: () => wasmPath });
setOC(oc);

for (const [name, shape] of [
  ["box", makeBaseBox(1000, 1200, 1800)],
  ["cylinder", makeCylinder(750, 2000)]
]) {
  try {
    const mesh = shape.mesh({ tolerance: 0.2, angularTolerance: 0.5 });
    assert.ok(mesh.vertices.length >= 9, `${name}: mesh vertices missing`);
    assert.ok(mesh.triangles.length >= 3, `${name}: mesh triangles missing`);
    assert.equal(mesh.triangles.length % 3, 0, `${name}: invalid triangle index count`);
    const step = shape.blobSTEP();
    const stl = shape.blobSTL({ binary: true, tolerance: 0.2, angularTolerance: 0.5 });
    assert.ok(step.size > 100, `${name}: STEP export is unexpectedly small`);
    assert.ok(stl.size > 100, `${name}: STL export is unexpectedly small`);
    console.log(`${name}: ${mesh.triangles.length / 3} triangles; STEP ${step.size} bytes; STL ${stl.size} bytes`);
  } finally {
    shape.delete();
  }
}
console.log("Replicad/OpenCascade runtime smoke passed.");
