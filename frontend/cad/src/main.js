import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import "./style.css";

const byId = id => document.getElementById(id);
const status = byId("status");
const metrics = byId("metrics");
const worker = new Worker(new URL("./geometry.worker.js", import.meta.url), { type: "module" });
let latest = null;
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
  worker.postMessage({ request_id, recipe: makeRecipe() });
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
  byId("step").disabled = false;
  byId("stl").disabled = false;
  status.textContent = "Exact solid generated. Kernel output is a derived preview, not yet saved to a project revision.";
  metrics.innerHTML = `<div><b>${result.mesh.triangle_count.toLocaleString()}</b><span>triangles</span></div><div><b>${result.kernel_version}</b><span>Replicad version</span></div><div><b>${result.input_sha256.slice(0, 12)}</b><span>input SHA-256</span></div>`;
});

worker.addEventListener("error", event => {
  byId("build").disabled = false;
  status.textContent = "Geometry worker failed: " + event.message;
});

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

status.textContent = "Geometry worker ready. Build a box or cylinder to initialise OpenCascade WebAssembly.";
