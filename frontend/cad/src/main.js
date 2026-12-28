import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import "./style.css";
import { toProjectGeometry } from "./recipe.js";

const byId = id => document.getElementById(id);
const status = byId("status");
const metrics = byId("metrics");
const worker = new Worker(new URL("./geometry.worker.js", import.meta.url), { type: "module" });
let latest = null;
let latestRecipe = null;
let pendingRecipe = null;
let requestCounter = 0;
const pending = new Map();

const scene = new THREE.Scene();
scene.background = new THREE.Color("#0b1118");
const camera = new THREE.PerspectiveCamera(45, 1, 0.001, 1000);
camera.position.set(4, 3, 4);
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "low-power" });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
byId("scene").appendChild(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
scene.add(new THREE.HemisphereLight(0xffffff, 0x263747, 2));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.2);
keyLight.position.set(4, 6, 5);
scene.add(keyLight);
const grid = new THREE.GridHelper(4, 20, 0x466070, 0x253746);
scene.add(grid);
const axes = new THREE.AxesHelper(0.5);
scene.add(axes);
let activeMesh = null;

function resize() {
  const host = byId("scene");
  const width = Math.max(1, host.clientWidth);
  const height = Math.max(1, host.clientHeight);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height, false);
}
window.addEventListener("resize", resize);
resize();

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();

function makeRecipe() {
  if (byId("shape-type").value === "box") {
    return {
      contract_version: "1.0",
      units: "m",
      type: "box",
      dimensions: {
        length: Number(byId("length").value),
        width: Number(byId("width").value),
        height: Number(byId("height").value)
      }
    };
  }
  return {
    contract_version: "1.0",
    units: "m",
    type: "cylinder",
    dimensions: {
      radius: Number(byId("radius").value),
      height: Number(byId("cylinder-height").value)
    }
  };
}

function build() {
  const request_id = ++requestCounter;
  status.textContent = "Building exact solid in the geometry worker…";
  byId("build").disabled = true;
  byId("step").disabled = true;
  byId("stl").disabled = true;
  pendingRecipe = makeRecipe();
  byId("save-project").disabled = true;
  worker.postMessage({ request_id, recipe: pendingRecipe });
}

worker.addEventListener("message", event => {
  const { request_id, result } = event.data;
  if (request_id !== requestCounter) return;
  byId("build").disabled = false;
  if (result.status !== "success") {
    status.textContent = result.error_code + ": " + result.message;
    return;
  }
  if (activeMesh) {
    scene.remove(activeMesh);
    activeMesh.geometry.dispose();
    activeMesh.material.dispose();
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(result.mesh.vertices, 3));
  if (result.mesh.normals.length === result.mesh.vertices.length) {
    geometry.setAttribute("normal", new THREE.BufferAttribute(result.mesh.normals, 3));
  } else {
    geometry.computeVertexNormals();
  }
  geometry.setIndex(new THREE.BufferAttribute(result.mesh.triangles, 1));
  geometry.computeBoundingSphere();
  activeMesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({
    color: 0x77d4b0, metalness: 0.12, roughness: 0.52, side: THREE.DoubleSide
  }));
  scene.add(activeMesh);
  const sphere = geometry.boundingSphere;
  controls.target.copy(sphere.center);
  const radius = Math.max(sphere.radius, 0.1);
  camera.position.set(radius * 2.7, radius * 2.1, radius * 2.7).add(sphere.center);
  camera.near = Math.max(radius / 100, 0.001);
  camera.far = radius * 100;
  camera.updateProjectionMatrix();
  controls.update();
  latest = result;
  latestRecipe = pendingRecipe;
  byId("step").disabled = false;
  byId("stl").disabled = false;
  byId("save-project").disabled = !byId("project-select").value || !byId("component-select").value;
  status.textContent = "Exact solid generated. Kernel output is a derived preview, not yet saved to a project revision.";
  metrics.innerHTML = `<div><b>${result.mesh.triangle_count.toLocaleString()}</b><span>triangles</span></div><div><b>${result.kernel_version}</b><span>Replicad version</span></div><div><b>${result.input_sha256.slice(0, 12)}</b><span>input SHA-256</span></div>`;
});

worker.addEventListener("error", event => {
  byId("build").disabled = false;
  status.textContent = "Geometry worker failed: " + event.message;
});

function bufferToBase64(buffer) {
  const bytes = new Uint8Array(buffer);
  let binary = "";
  const chunkSize = 0x8000;
  for (let offset = 0; offset < bytes.length; offset += chunkSize) {
    binary += String.fromCharCode(...bytes.subarray(offset, offset + chunkSize));
  }
  return btoa(binary);
}

function download(buffer, filename, mime) {
  const url = URL.createObjectURL(new Blob([buffer], { type: mime }));
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

byId("build").addEventListener("click", build);
byId("step").addEventListener("click", () => latest && download(latest.exports.step, "gaiagenesis-model.step", "application/step"));
byId("stl").addEventListener("click", () => latest && download(latest.exports.stl, "gaiagenesis-model.stl", "model/stl"));
byId("shape-type").addEventListener("change", () => {
  const box = byId("shape-type").value === "box";
  byId("box-fields").hidden = !box;
  byId("cylinder-fields").hidden = box;
});



async function loadProjects() {
  try {
    const response = await fetch("/api/projects");
    if (!response.ok) throw new Error("Could not load GAIAGENESIS projects");
    const data = await response.json();
    byId("project-select").innerHTML = '<option value="">Choose project</option>' +
      data.projects.map(project => '<option value="' + encodeURIComponent(project.project_id) + '">' +
        project.name + ' (' + project.project_id + ')</option>').join("");
  } catch (error) {
    status.textContent = "Project list unavailable: " + error.message;
  }
}

async function loadProjectComponents() {
  const projectId = byId("project-select").value;
  const selector = byId("component-select");
  selector.innerHTML = '<option value="">Choose component</option>';
  selector.disabled = true;
  byId("save-project").disabled = true;
  if (!projectId) return;
  try {
    const response = await fetch("/api/projects/" + projectId);
    if (!response.ok) throw new Error("Could not load selected project");
    const data = await response.json();
    const revision = data.project.design_revisions.find(item => item.revision_id === data.project.current_design_revision);
    selector.innerHTML += revision.components.map(component =>
      '<option value="' + encodeURIComponent(component.component_id) + '">' +
      component.name + ' · ' + component.category + '</option>'
    ).join("");
    selector.disabled = revision.components.length === 0;
    byId("save-project").disabled = !latestRecipe || revision.components.length === 0;
    const identity = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]];
    byId("assembly-json").value = JSON.stringify({
      contract_version: "1.0", units: "m",
      placements: revision.components.map(component => ({ component_id: component.component_id, transform: identity })),
      mates: []
    }, null, 2);
    if (!revision.components.length) status.textContent = "The selected project has no components. Add one in the Engineering Design Environment first.";
  } catch (error) {
    status.textContent = "Could not load project components: " + error.message;
  }
}

async function saveGeometryToProject() {
  if (!latestRecipe || !byId("project-select").value || !byId("component-select").value) return;
  const geometry = toProjectGeometry(latestRecipe);
  const projectId = byId("project-select").value;
  const componentId = byId("component-select").value;
  byId("save-project").disabled = true;
  status.textContent = "Saving geometry into a new immutable project design revision…";
  try {
    const payload = {
      component_id: componentId,
      geometry,
      kernel: "replicad",
      kernel_version: latest.kernel_version,
      input_sha256: latest.input_sha256,
      step_base64: bufferToBase64(latest.exports.step),
      stl_base64: bufferToBase64(latest.exports.stl)
    };
    const meshFile = byId("solver-mesh-file").files[0];
    if (meshFile) {
      const extension = meshFile.name.split(".").pop().toLowerCase();
      const format = { msh: "msh", vtu: "vtu", inp: "abaqus_inp" }[extension];
      if (!format) throw new Error("Unsupported solver mesh extension");
      payload.solver_mesh = {
        format,
        units: byId("solver-mesh-units").value,
        coordinate_system: byId("solver-mesh-coordinates").value,
        content_base64: bufferToBase64(await meshFile.arrayBuffer()),
        producer: "user-import",
        producer_version: "unspecified"
      };
    }
    const response = await fetch("/api/projects/" + projectId + "/cad-artifacts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "CAD artifact persistence failed");
    status.textContent = "STEP B-rep and derived STL persisted. New immutable design revision: " + data.design_revision_id + ". Artifact: " + data.artifact.artifact_id;
    await loadProjectComponents();
    byId("save-project").disabled = false;
  } catch (error) {
    status.textContent = "Could not save project geometry: " + error.message;
    byId("save-project").disabled = false;
  }
}

byId("project-select").addEventListener("change", loadProjectComponents);
byId("component-select").addEventListener("change", () => {
  byId("save-project").disabled = !latestRecipe || !byId("project-select").value || !byId("component-select").value;
});
byId("save-project").addEventListener("click", saveGeometryToProject);

async function readSketch() {
  const sketch = JSON.parse(byId("sketch-json").value);
  const response = await fetch("/api/sketch/solve", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(sketch)
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "Sketch solve failed");
  byId("sketch-result").textContent = JSON.stringify(result, null, 2);
  return sketch;
}
byId("solve-sketch").addEventListener("click", async () => {
  try { await readSketch(); } catch (error) { byId("sketch-result").textContent = error.message; }
});
byId("save-sketch").addEventListener("click", async () => {
  try {
    const projectId = byId("project-select").value;
    const componentId = byId("component-select").value;
    if (!projectId || !componentId) throw new Error("Choose a project and component first");
    const sketch = await readSketch();
    const response = await fetch("/api/projects/" + projectId + "/components/" + componentId + "/sketches", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ sketch })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Sketch persistence failed");
    byId("sketch-result").textContent = JSON.stringify(result, null, 2);
  } catch (error) { byId("sketch-result").textContent = error.message; }
});
byId("save-assembly").addEventListener("click", async () => {
  try {
    const projectId = byId("project-select").value;
    if (!projectId) throw new Error("Choose a project first");
    const assembly = JSON.parse(byId("assembly-json").value);
    const response = await fetch("/api/projects/" + projectId + "/assemblies", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(assembly)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Assembly save failed");
    byId("assembly-result").textContent = JSON.stringify(result, null, 2);
  } catch (error) { byId("assembly-result").textContent = error.message; }
});
loadProjects();

status.textContent = "Geometry worker ready. Build a box or cylinder to initialise OpenCascade WebAssembly.";
