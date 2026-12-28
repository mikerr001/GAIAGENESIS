import initOpenCascade from "replicad-opencascadejs";
import wasmUrl from "replicad-opencascadejs/wasm?url";
import * as Replicad from "replicad";
import { normalizeRecipe, metresToMillimetres } from "./recipe.js";

let kernelReady;

async function ensureKernel() {
  if (!kernelReady) {
    kernelReady = (async () => {
      const oc = await initOpenCascade({ locateFile: () => wasmUrl });
      Replicad.setOC(oc);
      return true;
    })();
  }
  return kernelReady;
}

async function digest(value) {
  const bytes = new TextEncoder().encode(JSON.stringify(value));
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, "0")).join("");
}

async function build(request) {
  const recipe = normalizeRecipe(request.recipe);
  await ensureKernel();

  let shape;
  if (recipe.type === "box") {
    const d = recipe.dimensions;
    shape = Replicad.makeBaseBox(
      metresToMillimetres(d.length),
      metresToMillimetres(d.width),
      metresToMillimetres(d.height)
    );
  } else if (recipe.type === "cylinder") {
    const d = recipe.dimensions;
    shape = Replicad.makeCylinder(
      metresToMillimetres(d.radius),
      metresToMillimetres(d.height)
    );
  } else {
    throw new TypeError("Recipe passed validation but has no builder");
  }

  try {
    const mesh = shape.mesh({ tolerance: 0.2, angularTolerance: 0.5 });
    const vertices = new Float32Array(mesh.vertices.map(value => value / 1000));
    const triangles = new Uint32Array(mesh.triangles);
    const normals = new Float32Array(mesh.normals);
    const step = await shape.blobSTEP().arrayBuffer();
    const stl = await shape.blobSTL({ binary: true, tolerance: 0.2, angularTolerance: 0.5 }).arrayBuffer();
    const inputHash = await digest(recipe);
    return {
      contract_version: "1.0",
      status: "success",
      maturity: "IMPLEMENTED",
      kernel: "replicad",
      kernel_version: "1.2.2",
      units: { project: "m", kernel: "mm", output: "m" },
      input_sha256: inputHash,
      mesh: { vertices, triangles, normals, triangle_count: triangles.length / 3 },
      exports: { step, stl },
      limitations: ["Primitive geometry preview only", "Not yet persisted into a GAIAGENESIS design revision", "No physics or biological performance is inferred"]
    };
  } finally {
    if (shape && typeof shape.delete === "function") shape.delete();
  }
}

self.addEventListener("message", async event => {
  const { request_id, recipe } = event.data || {};
  try {
    const result = await build({ recipe });
    self.postMessage({ request_id, result }, [
      result.mesh.vertices.buffer,
      result.mesh.triangles.buffer,
      result.mesh.normals.buffer,
      result.exports.step,
      result.exports.stl
    ]);
  } catch (error) {
    self.postMessage({
      request_id,
      result: {
        contract_version: "1.0",
        status: "error",
        error_code: error instanceof RangeError ? "INVALID_DIMENSION" : "GEOMETRY_BUILD_FAILED",
        message: error instanceof Error ? error.message : String(error)
      }
    });
  }
});
